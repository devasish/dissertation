"""
Benchmark runner — runs all three systems on any configured use case.

Supports both the default ecommerce setup and any UseCaseSession loaded
from a YAML config file.
"""

from __future__ import annotations
import json
import time
from tqdm import tqdm

from src.core.datasource import DataSource
from src.core.llm_backend import LLMBackend
import src.baseline.vanilla_llm as baseline
import src.rlm.official_processor as rlm      # official rlms library (System 2)
import src.harness.controller as harness       # harness over custom RLM loop (System 3)
from src.evaluation.metrics import compare_systems
from src.config import RESULTS_DIR, RLM_MAX_STEPS


def run_all(
    questions: list | None = None,
    question_ids: list[str] | None = None,
    verbose: bool = True,
    save_results: bool = True,
    data_source: DataSource | None = None,
    llm_backend: LLMBackend | None = None,
    usecase_name: str = "default",
) -> dict:
    """
    Run all three systems on a question set.

    Pass data_source + llm_backend to switch use cases.
    Omit both to run the default ecommerce + Gemini benchmark.
    """
    # Default: ecommerce benchmark
    if questions is None:
        from src.data.benchmark import get_all_questions
        questions = get_all_questions()

    if question_ids:
        questions = [q for q in questions if q.qid in question_ids]

    print(f"\n{'='*60}")
    print(f"RLM Benchmark — {usecase_name}")
    print(f"Questions: {len(questions)} | Systems: 3")
    print(f"{'='*60}\n")

    # System 1: Baseline
    print("Running System 1: Vanilla LLM Baseline…")
    baseline_results = []
    for q in tqdm(questions, desc="Baseline", disable=not verbose):
        result = baseline.answer(q.question, data_source=data_source, llm_backend=llm_backend)
        result["qid"] = q.qid
        result["accuracy"] = _score(q, result["answer"])
        # CRI: baseline makes one call — no loops, no cache
        result["cri"] = _compute_cri(result["accuracy"], loop_count=0, max_steps=1,
                                     cache_hits=0, total_commands=1)
        baseline_results.append(result)

    # System 2: RLM (official rlms library)
    print("\nRunning System 2: RLM — official rlms library (Zhang et al. 2025)…")
    rlm_results = []
    for q in tqdm(questions, desc="RLM (official)", disable=not verbose):
        result = rlm.answer(q.question, data_source=data_source, llm_backend=llm_backend)
        result["qid"] = q.qid
        result["accuracy"] = _score(q, result["answer"])
        # CRI: official library has no loop detection or cache
        steps = max(result.get("steps", 1), 1)
        result["cri"] = _compute_cri(result["accuracy"], loop_count=0,
                                     max_steps=RLM_MAX_STEPS, cache_hits=0,
                                     total_commands=steps)
        rlm_results.append(result)

    # System 3: Harness-RLM (CAHF)
    print("\nRunning System 3: Harness-RLM (CAHF)…")
    harness_results = []
    for q in tqdm(questions, desc="Harness-RLM (CAHF)", disable=not verbose):
        result = harness.answer(q.question, data_source=data_source, llm_backend=llm_backend)
        result["qid"] = q.qid
        result["accuracy"] = _score(q, result["answer"])
        # CRI: use full CAHF components recorded by controller
        components = result.get("cri_components", {})
        result["cri"] = _compute_cri(
            result["accuracy"],
            loop_count=components.get("loop_count", 0),
            max_steps=components.get("max_steps", RLM_MAX_STEPS),
            cache_hits=components.get("cache_hits", 0),
            total_commands=max(components.get("total_commands", 1), 1),
        )
        harness_results.append(result)

    comparison = compare_systems(baseline_results, rlm_results, harness_results)
    output = {
        "run_timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "usecase": usecase_name,
        "baseline": baseline_results,
        "rlm": rlm_results,
        "harness_rlm": harness_results,
        "comparison": comparison,
    }

    if save_results:
        out_path = RESULTS_DIR / f"benchmark_{usecase_name}_{time.strftime('%Y%m%d_%H%M%S')}.json"
        with open(out_path, "w") as f:
            json.dump(output, f, indent=2)
        print(f"\nResults saved: {out_path}")

        sample_path = RESULTS_DIR / "sample_results.json"
        with open(sample_path, "w") as f:
            json.dump(output, f, indent=2)
        print(f"Sample results updated: {sample_path}")

    _print_summary(comparison, baseline_results, rlm_results, harness_results)
    return output


def run_from_session(session, verbose: bool = True, save_results: bool = True) -> dict:
    """Run a benchmark from a UseCaseSession loaded via usecases.loader."""
    return run_all(
        questions=session.benchmark or None,
        verbose=verbose,
        save_results=save_results,
        data_source=session.data_source,
        llm_backend=session.llm_backend,
        usecase_name=session.name,
    )


def _compute_cri(
    accuracy: float,
    loop_count: int,
    max_steps: int,
    cache_hits: int,
    total_commands: int,
) -> dict:
    from src.harness.context_analyzer import ContextAnalyzer
    return ContextAnalyzer().compute(accuracy, loop_count, max_steps,
                                     cache_hits, total_commands).to_dict()


def _score(question, answer_text: str) -> float:
    from src.data.benchmark import score_answer as _legacy_score
    if hasattr(question, "key_terms"):
        return _legacy_score(question, answer_text)
    if hasattr(question, "keywords"):
        return question.score(answer_text)
    return 0.0


def _mean_cri(results: list[dict]) -> float:
    scores = [r["cri"]["cri"] for r in results if "cri" in r]
    return sum(scores) / len(scores) if scores else 0.0


def _print_summary(comparison: dict, baseline_results=None, rlm_results=None, harness_results=None) -> None:
    b = comparison["baseline"]
    r = comparison["rlm"]
    h = comparison["harness_rlm"]
    imp = comparison["improvements"]

    b_cri = _mean_cri(baseline_results) if baseline_results else 0.0
    r_cri = _mean_cri(rlm_results) if rlm_results else 0.0
    h_cri = _mean_cri(harness_results) if harness_results else 0.0

    print(f"\n{'='*60}")
    print("RESULTS SUMMARY")
    print(f"{'='*60}")
    print(f"{'Metric':<30} {'Baseline':>12} {'RLM':>12} {'CAHF-RLM':>14}")
    print("-" * 70)
    print(f"{'Accuracy (mean)':30} "
          f"{b['accuracy']['mean']:>12.3f} "
          f"{r['accuracy']['mean']:>12.3f} "
          f"{h['accuracy']['mean']:>14.3f}")
    print(f"{'CRI (mean — lower is better)':30} "
          f"{b_cri:>12.3f} "
          f"{r_cri:>12.3f} "
          f"{h_cri:>14.3f}")
    print(f"{'Tokens (mean per query)':30} "
          f"{b['total_tokens']['mean']:>12,.0f} "
          f"{r['total_tokens']['mean']:>12,.0f} "
          f"{h['total_tokens']['mean']:>14,.0f}")
    print(f"{'Latency (mean, s)':30} "
          f"{b['latency_s']['mean']:>12.2f} "
          f"{r['latency_s']['mean']:>12.2f} "
          f"{h['latency_s']['mean']:>14.2f}")
    print()
    hb = imp["harness_vs_baseline"]
    print("IMPROVEMENTS (CAHF-RLM vs Baseline):")
    print(f"  Accuracy delta:  {hb['accuracy_delta']:+.1f}%")
    print(f"  CRI reduction:   {((b_cri - h_cri) / b_cri * 100) if b_cri > 0 else 0:+.1f}%")
    print(f"  Token savings:   {hb['token_savings_pct']:+.1f}%")
    print(f"  Latency delta:   {hb['latency_delta_pct']:+.1f}%")
