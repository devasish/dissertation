"""
RLM Server — OpenAI-compatible drop-in endpoint (Mode 1: generic long-context).

Wherever you currently call an LLM, change only base_url:

  Python / openai SDK:
    client = OpenAI(base_url="http://localhost:8080", api_key="any")
    response = client.chat.completions.create(model="rlm", messages=[...])

  LangChain:
    from langchain_openai import ChatOpenAI
    llm = ChatOpenAI(base_url="http://localhost:8080", api_key="any", model="rlm")

  curl:
    curl http://localhost:8080/v1/chat/completions \\
      -H "Content-Type: application/json" \\
      -d '{"model":"rlm","messages":[{"role":"system","content":"<big doc>"},
                                      {"role":"user","content":"question"}]}'

Message → RLM mapping:
  system message(s) + earlier turns  →  context  (REPL `context` variable)
  last user message                  →  root_prompt (the actual query)

Run:
  cd dissertation/
  venv/bin/uvicorn server.rlm_server:app --host 0.0.0.0 --port 8080 --reload
"""

from __future__ import annotations

import asyncio
import json
import os
import queue
import sys
import threading
import time
import uuid
from typing import AsyncIterator, Optional

# Make sure project root is on path when run directly
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, Field


# ── App ──────────────────────────────────────────────────────────────────────

app = FastAPI(
    title="RLM Server",
    description=(
        "OpenAI-compatible API backed by the official Recursive Language Model library "
        "(Zhang et al. arXiv:2512.24601). Drop-in replacement for any OpenAI-compatible client."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Request / Response models ─────────────────────────────────────────────────

class Message(BaseModel):
    role: str           # "system" | "user" | "assistant"
    content: str


class ChatCompletionRequest(BaseModel):
    model: str = "rlm"
    messages: list[Message]
    temperature: float = 0.1
    max_tokens: Optional[int] = None
    stream: bool = False
    # RLM-specific extensions — ignored by standard clients, optional
    rlm_max_iterations: int = Field(default=10)
    rlm_verbose: bool = Field(default=False)


class DeltaMessage(BaseModel):
    role: Optional[str] = None
    content: Optional[str] = None


class StreamChoice(BaseModel):
    index: int
    delta: DeltaMessage
    finish_reason: Optional[str] = None


class Choice(BaseModel):
    index: int
    message: Message
    finish_reason: str


class UsageInfo(BaseModel):
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


class ChatCompletionResponse(BaseModel):
    id: str
    object: str = "chat.completion"
    created: int
    model: str
    choices: list[Choice]
    usage: UsageInfo
    # Extra diagnostics (non-standard, ignored by vanilla clients)
    rlm_metadata: Optional[dict] = None


# ── Message extraction ────────────────────────────────────────────────────────

def _extract_context_and_query(messages: list[Message]) -> tuple[str, str | None]:
    """
    Map OpenAI-style messages → (context_payload, root_prompt).

    Strategy
    --------
    - The last user message is the query (root_prompt).
    - Everything that came before it — system prompt(s), earlier user/assistant
      turns — is concatenated as the context payload (goes into the REPL
      `context` variable).
    - If there is no preceding content, context_payload == root_prompt (the RLM
      still works; it treats the full text as its context).

    Examples
    --------
    [system: big_doc, user: question]
        → context = big_doc, query = question  ✓ canonical

    [user: question_only]
        → context = question_only, query = question_only  (RLM handles gracefully)

    [system: big_doc, user: Q1, assistant: A1, user: Q2]
        → context = big_doc + Q1 + A1, query = Q2  (multi-turn)
    """
    if not messages:
        return "", None

    # Find the index of the last user message
    last_user_idx: int | None = None
    for i in range(len(messages) - 1, -1, -1):
        if messages[i].role == "user":
            last_user_idx = i
            break

    if last_user_idx is None:
        # No user message — treat everything as context, no query
        context = "\n\n---\n\n".join(m.content for m in messages)
        return context, None

    root_prompt = messages[last_user_idx].content

    context_parts = [m.content for m in messages[:last_user_idx]]
    context_payload = "\n\n---\n\n".join(context_parts) if context_parts else root_prompt

    return context_payload, root_prompt


# ── Core RLM execution (blocking — always run in a thread) ────────────────────

def _run_rlm_blocking(
    context_payload: str,
    root_prompt: str | None,
    max_iterations: int,
    verbose: bool,
    event_queue: queue.Queue | None,
) -> dict:
    """
    Run RLM.completion() synchronously and return a result dict.
    Safe to call from any thread.
    Publishes events to event_queue when streaming is active.
    """
    from rlm import RLM
    from src.config import GEMINI_API_KEY, GEMINI_MODEL

    iterations_done: list[dict] = []

    def on_iter_complete(depth: int, iter_num: int, duration: float):
        entry = {"iter": iter_num, "duration_s": round(duration, 2)}
        iterations_done.append(entry)
        if event_queue is not None:
            event_queue.put({"type": "iteration", **entry})

    rlm = RLM(
        backend="gemini",
        backend_kwargs={
            "model_name": GEMINI_MODEL,
            "api_key": GEMINI_API_KEY,
        },
        environment="local",
        max_iterations=max_iterations,
        verbose=verbose,
        on_iteration_complete=on_iter_complete,
    )

    start = time.perf_counter()
    try:
        result = rlm.completion(prompt=context_payload, root_prompt=root_prompt)
        answer = result.response
        usage = result.usage_summary
        in_tok = usage.total_input_tokens
        out_tok = usage.total_output_tokens
        error = None
    except Exception as exc:
        answer = f"[RLM Error] {exc}"
        in_tok = out_tok = 0
        error = str(exc)

    latency = time.perf_counter() - start

    out = {
        "answer": answer,
        "input_tokens": in_tok,
        "output_tokens": out_tok,
        "total_tokens": in_tok + out_tok,
        "latency_s": round(latency, 2),
        "iterations": iterations_done,
        "error": error,
    }
    if event_queue is not None:
        event_queue.put({"type": "done", "result": out})
    return out


# ── Streaming helpers ─────────────────────────────────────────────────────────

def _sse_chunk(
    content: str,
    model: str,
    cid: str,
    finish_reason: str | None = None,
) -> str:
    """Format one SSE chunk in OpenAI streaming format."""
    payload = {
        "id": cid,
        "object": "chat.completion.chunk",
        "created": int(time.time()),
        "model": model,
        "choices": [{
            "index": 0,
            "delta": {"role": "assistant", "content": content} if content else {},
            "finish_reason": finish_reason,
        }],
    }
    return f"data: {json.dumps(payload)}\n\n"


async def _stream_response(
    context_payload: str,
    root_prompt: str | None,
    model: str,
    max_iterations: int,
    verbose: bool,
) -> AsyncIterator[str]:
    """
    Async generator that:
    1. Starts RLM in a background thread.
    2. Yields iteration progress notes as SSE chunks while RLM runs.
    3. Yields the final answer as one chunk, then [DONE].
    """
    cid = f"chatcmpl-{uuid.uuid4().hex[:8]}"
    eq: queue.Queue = queue.Queue()

    thread = threading.Thread(
        target=_run_rlm_blocking,
        args=(context_payload, root_prompt, max_iterations, verbose, eq),
        daemon=True,
    )
    thread.start()

    # First chunk: role preamble (OpenAI convention)
    yield _sse_chunk("", model, cid)

    while True:
        try:
            event = eq.get(timeout=0.3)
        except queue.Empty:
            # Keep the connection alive while RLM iterates
            yield ": ping\n\n"
            await asyncio.sleep(0)
            continue

        if event["type"] == "iteration":
            note = f"\n[RLM — iteration {event['iter']} completed in {event['duration_s']}s]"
            yield _sse_chunk(note, model, cid)
            await asyncio.sleep(0)

        elif event["type"] == "done":
            res = event["result"]
            yield _sse_chunk("\n\n" + res["answer"], model, cid)
            yield _sse_chunk("", model, cid, finish_reason="stop")
            yield "data: [DONE]\n\n"
            break

    thread.join(timeout=5)


# ── Routes ───────────────────────────────────────────────────────────────────

@app.get("/")
def root():
    return {
        "service": "RLM Server",
        "version": "1.0.0",
        "compatible_with": "OpenAI Chat Completions API v1",
        "endpoints": ["/v1/chat/completions", "/v1/models", "/health"],
        "note": "Mode 1 (generic): system message = context, last user message = query",
    }


@app.get("/v1/models")
def list_models():
    return {
        "object": "list",
        "data": [
            {
                "id": "rlm",
                "object": "model",
                "created": 1700000000,
                "owned_by": "rlm-dissertation",
                "description": "Recursive Language Model — generic long-context mode",
            },
            {
                "id": "rlm-gemini",
                "object": "model",
                "created": 1700000000,
                "owned_by": "rlm-dissertation",
                "description": "RLM with Gemini 2.5 Flash backend",
            },
        ],
    }


@app.post("/v1/chat/completions")
async def chat_completions(request: ChatCompletionRequest):
    if not request.messages:
        raise HTTPException(status_code=400, detail="messages must not be empty")

    context_payload, root_prompt = _extract_context_and_query(request.messages)

    if request.stream:
        return StreamingResponse(
            _stream_response(
                context_payload,
                root_prompt,
                request.model,
                request.rlm_max_iterations,
                request.rlm_verbose,
            ),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "X-Accel-Buffering": "no",
            },
        )

    # Non-streaming — run blocking RLM in thread pool so we don't stall the loop
    result = await asyncio.to_thread(
        _run_rlm_blocking,
        context_payload,
        root_prompt,
        request.rlm_max_iterations,
        request.rlm_verbose,
        None,
    )

    if result["error"]:
        raise HTTPException(status_code=500, detail=result["error"])

    cid = f"chatcmpl-{uuid.uuid4().hex[:8]}"
    return ChatCompletionResponse(
        id=cid,
        created=int(time.time()),
        model=request.model,
        choices=[Choice(
            index=0,
            message=Message(role="assistant", content=result["answer"]),
            finish_reason="stop",
        )],
        usage=UsageInfo(
            prompt_tokens=result["input_tokens"],
            completion_tokens=result["output_tokens"],
            total_tokens=result["total_tokens"],
        ),
        rlm_metadata={
            "latency_s": result["latency_s"],
            "iterations": result["iterations"],
        },
    )


@app.get("/health")
def health():
    from src.config import GEMINI_API_KEY
    return {
        "status": "ok",
        "timestamp": int(time.time()),
        "gemini_key_set": bool(GEMINI_API_KEY),
    }
