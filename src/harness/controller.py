"""
System 3 — Context-Aware Harness Framework (CAHF).
The primary academic contribution of this dissertation.

CAHF wraps the RLM inference loop with six modules:
  - ExecutionController : step limits + token budget
  - LoopDetector        : Jaccard-based repetition detection
  - ResultCache         : memoisation of REPL outputs
  - ContextAnalyzer     : computes Context Rot Index (CRI) per step
  - AdaptivePlanner     : issues execution advisories based on running CRI
  - OutputEvaluator     : post-hoc final CRI (in evaluation runner)

DataSource and LLMBackend are fully pluggable — defaults to ecommerce + Gemini.
"""

from __future__ import annotations
import time

from src.config import (
    RLM_MAX_STEPS, RLM_MAX_TOKENS,
    HARNESS_LOOP_SIMILARITY_THRESHOLD, HARNESS_CACHE_ENABLED,
)
from src.core.datasource import DataSource
from src.core.llm_backend import LLMBackend
from src.rlm.repl import REPLEnvironment
from src.rlm.processor import _build_system_prompt, _extract_json
from src.harness.loop_detector import LoopDetector
from src.harness.cache import ResultCache
from src.harness.context_analyzer import ContextAnalyzer
from src.harness.adaptive_planner import AdaptivePlanner, Advisory


class HarnessEvent:
    def __init__(self, step: int, event_type: str, detail: str):
        self.step = step
        self.event_type = event_type
        self.detail = detail

    def to_dict(self) -> dict:
        return {"step": self.step, "event_type": self.event_type, "detail": self.detail}


class ExecutionController:
    def __init__(self, max_steps: int = RLM_MAX_STEPS, max_tokens: int = RLM_MAX_TOKENS):
        self.max_steps = max_steps
        self.max_tokens = max_tokens
        self.steps_used = 0
        self.tokens_used = 0

    def tick(self, tokens: int = 0) -> bool:
        self.steps_used += 1
        self.tokens_used += tokens
        return self.steps_used <= self.max_steps and self.tokens_used <= self.max_tokens

    def can_continue(self) -> bool:
        return self.steps_used < self.max_steps and self.tokens_used < self.max_tokens

    def remaining_steps(self) -> int:
        return max(0, self.max_steps - self.steps_used)

    def remaining_tokens(self) -> int:
        return max(0, self.max_tokens - self.tokens_used)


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
    max_tokens: int | None = None,
    loop_threshold: float = HARNESS_LOOP_SIMILARITY_THRESHOLD,
    cache_enabled: bool = HARNESS_CACHE_ENABLED,
    data_source: DataSource | None = None,
    llm_backend: LLMBackend | None = None,
) -> dict:
    """Answer a query using the Harness-controlled RLM."""
    ds = data_source or _default_datasource()
    llm = llm_backend or _default_llm_backend()
    if model_name:
        from src.llm_backends.gemini_backend import GeminiBackend
        if isinstance(llm, GeminiBackend):
            llm = GeminiBackend(model_id=model_name)

    max_steps = max_steps or RLM_MAX_STEPS
    max_tokens = max_tokens or RLM_MAX_TOKENS

    repl = REPLEnvironment(data_source=ds)
    loop_detector = LoopDetector(similarity_threshold=loop_threshold)
    cache = ResultCache()
    controller = ExecutionController(max_steps=max_steps, max_tokens=max_tokens)
    analyzer = ContextAnalyzer()
    planner = AdaptivePlanner()
    harness_events: list[HarnessEvent] = []
    bypass_cache_once: bool = False

    system_prompt = _build_system_prompt(ds)

    total_input_tokens = 0
    total_output_tokens = 0
    start = time.perf_counter()
    final_answer = ""
    conversation: list[dict] = [
        {"role": "user", "parts": [
            f"{system_prompt}\n\n"
            f"HARNESS ACTIVE: {max_steps} steps, {max_tokens:,} token budget.\n\n"
            f"QUERY: {query}\n\nStart by issuing your first command."
        ]}
    ]

    step = 0
    while controller.can_continue():
        step += 1
        try:
            contents = llm.build_contents(conversation)
            in_toks = llm.count_tokens(contents)
            total_input_tokens += in_toks

            if not controller.tick(tokens=in_toks):
                harness_events.append(HarnessEvent(step, "STEP_LIMIT", f"Limit reached at step {step}"))
                break

            model_text = llm.generate(contents, temperature=0.1, max_output_tokens=512)
            out_toks = llm.count_tokens(model_text)
            total_output_tokens += out_toks
            controller.tokens_used += out_toks
        except Exception as e:
            final_answer = f"[ERROR at step {step}] {e}"
            break

        conversation.append({"role": "model", "parts": [model_text]})
        cmd_obj = _extract_json(model_text)

        if cmd_obj is None:
            conversation.append({"role": "user", "parts": [
                "Not valid JSON. Issue exactly one command as a JSON object."
            ]})
            continue

        command = cmd_obj.get("command", "").upper()
        params = cmd_obj.get("params", {})

        if command == "ANSWER":
            final_answer = params.get("answer", model_text)
            repl.execute("ANSWER", params)
            break

        # ── Harness: Loop detection ───────────────────────────────────────────
        is_loop, similarity, matched_step = loop_detector.check(command, params)
        if is_loop:
            detail = f"'{command}' {similarity:.0%} similar to step {matched_step + 1}"
            harness_events.append(HarnessEvent(step, "LOOP_BLOCKED", detail))
            cached = cache.get(command, params)
            if cached:
                msg = (
                    f"[HARNESS] Loop blocked — reusing cached result for {command}.\n"
                    f"CACHED:\n{cached}\n\nSteps left: {controller.remaining_steps()}."
                )
            else:
                msg = (
                    f"[HARNESS] Loop blocked — '{command}' already issued at step {matched_step + 1}. "
                    f"Use gathered info and issue ANSWER."
                )
            conversation.append({"role": "user", "parts": [msg]})
            continue

        # ── Harness: Cache lookup ─────────────────────────────────────────────
        _skip_cache = bypass_cache_once
        bypass_cache_once = False  # consume the flag regardless
        if cache_enabled and not _skip_cache:
            cached = cache.get(command, params)
            if cached:
                harness_events.append(HarnessEvent(step, "CACHE_HIT", f"{command} from cache"))
                repl.execute(command, params, cached_output=cached)
                conversation.append({"role": "user", "parts": [
                    f"[HARNESS] Cache hit for {command}.\nCACHED:\n{cached}\n\n"
                    f"Steps left: {controller.remaining_steps()}."
                ]})
                continue

        # ── Execute command ───────────────────────────────────────────────────
        result = repl.execute(command, params)
        if cache_enabled:
            cache.put(command, params, result.output)

        conversation.append({"role": "user", "parts": [
            f"COMMAND: {command}\nRESULT:\n{result.output}\n\n"
            f"Steps left: {controller.remaining_steps()} | "
            f"Tokens left: {controller.remaining_tokens():,}. Next command or ANSWER."
        ]})

        # ── CAHF: Context Analyzer + Adaptive Planner ────────────────────────
        _running_cri = analyzer.compute_running(
            loop_count=loop_detector.loop_count(),
            steps_so_far=step,
            cache_hits=cache.hits,
            total_commands=step,
        )
        _advice = planner.advise(
            running_cri=_running_cri,
            steps_remaining=controller.remaining_steps(),
            loop_ratio=loop_detector.loop_count() / max(step, 1),
            redundancy_ratio=cache.hits / max(step, 1),
        )
        if _advice.advisory == Advisory.FORCE_CONCLUDE:
            harness_events.append(HarnessEvent(step, "CAHF_FORCE_CONCLUDE", _advice.reason))
            conversation.append({"role": "user", "parts": [_advice.hint_message]})
        elif _advice.advisory == Advisory.BROADEN:
            harness_events.append(HarnessEvent(step, "CAHF_BROADEN", _advice.reason))
            conversation.append({"role": "user", "parts": [_advice.hint_message]})
        elif _advice.advisory == Advisory.REFRESH:
            bypass_cache_once = True
            harness_events.append(HarnessEvent(step, "CAHF_REFRESH", _advice.reason))

    if not final_answer:
        conversation.append({"role": "user", "parts": [
            "Budget exhausted. Issue ANSWER now with your best answer."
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
            final_answer = "Budget exhausted without a conclusive answer."

    return {
        "answer": final_answer,
        "input_tokens": total_input_tokens,
        "output_tokens": total_output_tokens,
        "total_tokens": total_input_tokens + total_output_tokens,
        "latency_s": round(time.perf_counter() - start, 2),
        "model": llm.model_id,
        "system": "harness_rlm",
        "steps": step,
        "trace": repl.get_trace(),
        "datasource": ds.name,
        "harness_events": [e.to_dict() for e in harness_events],
        "loop_events": loop_detector.get_report(),
        "cache_stats": cache.get_stats(),
        "cri_components": {
            "loop_count": loop_detector.loop_count(),
            "max_steps": max_steps,
            "cache_hits": cache.hits,
            "total_commands": step,
            "running_cri_history": analyzer.running_history(),
            "peak_running_cri": analyzer.peak_running_cri(),
        },
        "planner_interventions": planner.get_interventions(),
        "controller_stats": {
            "steps_used": controller.steps_used,
            "tokens_used": controller.tokens_used,
            "max_steps": controller.max_steps,
            "max_tokens": controller.max_tokens,
        },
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
            print(f"  [Harness-RLM] {q.qid}: {q.question[:60]}…")
        result = answer(q.question, data_source=data_source, llm_backend=llm_backend)
        result["qid"] = q.qid
        if hasattr(q, "key_terms"):
            result["accuracy"] = _legacy_score(q, result["answer"])
        elif hasattr(q, "keywords"):
            result["accuracy"] = q.score(result["answer"])
        else:
            result["accuracy"] = 0.0
        results.append(result)
    return results
