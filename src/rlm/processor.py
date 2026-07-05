"""
System 2 — RLM Processor.
Implements the Recursive Language Model inference loop from Zhang et al. 2025.

The model iteratively issues commands, the REPL executes them against the
configured DataSource, and results are fed back until ANSWER or max steps.

DataSource and LLMBackend are fully pluggable — default to ecommerce + Gemini
for backward compatibility.
"""

from __future__ import annotations
import json
import time
import re

from src.config import RLM_MAX_STEPS
from src.core.datasource import DataSource
from src.core.llm_backend import LLMBackend
from src.rlm.repl import REPLEnvironment


def _build_system_prompt(data_source: DataSource) -> str:
    return (
        f"You are an AI agent analyzing {data_source.description}.\n"
        "Answer queries by iteratively issuing commands to examine relevant portions of the data.\n"
        "Do NOT answer from memory — use ONLY data retrieved through commands.\n\n"
        f"{data_source.get_commands_prompt()}\n\n"
        "RULES:\n"
        "- Issue EXACTLY ONE command per response (valid JSON only, no extra text)\n"
        "- Start with INDEX or SEARCH to scope the data\n"
        "- Issue ANSWER only when you have sufficient information to respond accurately"
    )


def _extract_json(text: str) -> dict | None:
    """Extract the first JSON object from model output (3 fallback strategies)."""
    for attempt in [
        lambda t: json.loads(t.strip()),
        lambda t: (
            json.loads(m.group()) if (m := re.search(r'\{.*?\}', t, re.DOTALL)) else None
        ),
        lambda t: (
            json.loads(m.group(1))
            if (m := re.search(r'```(?:json)?\s*(\{.*?\})\s*```', t, re.DOTALL))
            else None
        ),
    ]:
        try:
            result = attempt(text)
            if result is not None:
                return result
        except (json.JSONDecodeError, AttributeError):
            continue
    return None


def _default_datasource() -> DataSource:
    from src.datasources.catalog_source import CatalogSource
    return CatalogSource()


def _default_llm_backend() -> LLMBackend:
    from src.llm_backends.gemini_backend import GeminiBackend
    return GeminiBackend()


def answer(
    query: str,
    model_name: str | None = None,
    max_steps: int | None = None,
    data_source: DataSource | None = None,
    llm_backend: LLMBackend | None = None,
) -> dict:
    """Answer a query using the RLM inference loop."""
    ds = data_source or _default_datasource()
    llm = llm_backend or _default_llm_backend()
    if model_name:
        # model_name override: re-wrap with explicit model id
        from src.llm_backends.gemini_backend import GeminiBackend
        if isinstance(llm, GeminiBackend):
            llm = GeminiBackend(model_id=model_name)
    max_steps = max_steps or RLM_MAX_STEPS

    repl = REPLEnvironment(data_source=ds)
    system_prompt = _build_system_prompt(ds)

    total_input_tokens = 0
    total_output_tokens = 0
    start = time.perf_counter()
    final_answer = ""
    conversation: list[dict] = [
        {"role": "user", "parts": [
            f"{system_prompt}\n\nQUERY: {query}\n\nStart by issuing your first command."
        ]}
    ]

    step = 0
    while step < max_steps:
        step += 1
        try:
            contents = llm.build_contents(conversation)
            total_input_tokens += llm.count_tokens(contents)
            model_text = llm.generate(contents, temperature=0.1, max_output_tokens=512)
            total_output_tokens += llm.count_tokens(model_text)
        except Exception as e:
            final_answer = f"[ERROR at step {step}] {e}"
            break

        conversation.append({"role": "model", "parts": [model_text]})
        cmd_obj = _extract_json(model_text)

        if cmd_obj is None:
            conversation.append({"role": "user", "parts": [
                "Your response was not valid JSON. Issue exactly one command as a JSON object."
            ]})
            continue

        command = cmd_obj.get("command", "").upper()
        params = cmd_obj.get("params", {})

        if command == "ANSWER":
            final_answer = params.get("answer", model_text)
            repl.execute("ANSWER", params)
            break

        result = repl.execute(command, params)
        conversation.append({"role": "user", "parts": [
            f"COMMAND EXECUTED: {command}\nRESULT:\n{result.output}\n\n"
            f"Step {step}/{max_steps} used. Issue your next command or ANSWER when ready."
        ]})

    if not final_answer:
        conversation.append({"role": "user", "parts": [
            f"Maximum steps ({max_steps}) reached. Issue ANSWER now with your best answer."
        ]})
        try:
            contents = llm.build_contents(conversation)
            model_text = llm.generate(contents, temperature=0.1, max_output_tokens=512)
            cmd_obj = _extract_json(model_text)
            final_answer = (
                cmd_obj.get("params", {}).get("answer", model_text)
                if cmd_obj and cmd_obj.get("command") == "ANSWER"
                else model_text
            )
        except Exception:
            final_answer = "Max steps reached without a conclusive answer."

    return {
        "answer": final_answer,
        "input_tokens": total_input_tokens,
        "output_tokens": total_output_tokens,
        "total_tokens": total_input_tokens + total_output_tokens,
        "latency_s": round(time.perf_counter() - start, 2),
        "model": llm.model_id,
        "system": "rlm",
        "steps": step,
        "trace": repl.get_trace(),
        "datasource": ds.name,
    }


def run_benchmark(
    questions: list,
    verbose: bool = False,
    data_source: DataSource | None = None,
    llm_backend: LLMBackend | None = None,
) -> list[dict]:
    from src.data.benchmark import score_answer as _legacy_score
    results = []
    for q in questions:
        if verbose:
            print(f"  [RLM] {q.qid}: {q.question[:60]}…")
        result = answer(q.question, data_source=data_source, llm_backend=llm_backend)
        result["qid"] = q.qid
        # Support both legacy BenchmarkQuestion (key_terms) and new format (keywords)
        if hasattr(q, "key_terms"):
            result["accuracy"] = _legacy_score(q, result["answer"])
        elif hasattr(q, "keywords"):
            result["accuracy"] = q.score(result["answer"])
        else:
            result["accuracy"] = 0.0
        results.append(result)
    return results
