"""
Evaluation metrics for comparing the three systems.
Computes accuracy, token efficiency, latency, and harness impact.
"""

from __future__ import annotations
from typing import List
import statistics


def compute_summary(results: list[dict]) -> dict:
    """Aggregate metrics for a list of result dicts from a single system."""
    if not results:
        return {}

    accuracies = [r.get("accuracy", 0.0) for r in results]
    tokens = [r.get("total_tokens", 0) for r in results]
    latencies = [r.get("latency_s", 0.0) for r in results]
    steps = [r.get("steps", 1) for r in results]

    return {
        "system": results[0].get("system", "unknown"),
        "n_questions": len(results),
        "accuracy": {
            "mean": round(statistics.mean(accuracies), 3),
            "median": round(statistics.median(accuracies), 3),
        },
        "total_tokens": {
            "mean": round(statistics.mean(tokens)),
            "median": round(statistics.median(tokens)),
            "total": sum(tokens),
        },
        "latency_s": {
            "mean": round(statistics.mean(latencies), 2),
            "median": round(statistics.median(latencies), 2),
            "total": round(sum(latencies), 2),
        },
        "steps": {
            "mean": round(statistics.mean(steps), 1),
            "max": max(steps),
        },
    }


def compare_systems(
    baseline_results: list[dict],
    rlm_results: list[dict],
    harness_results: list[dict],
) -> dict:
    """
    Produce a side-by-side comparison of all three systems.
    Returns improvement percentages relative to baseline.
    """
    b = compute_summary(baseline_results)
    r = compute_summary(rlm_results)
    h = compute_summary(harness_results)

    def pct_change(new_val, base_val, lower_is_better=False):
        if base_val == 0:
            return 0.0
        change = (new_val - base_val) / base_val * 100
        return round(change if not lower_is_better else -change, 1)

    base_tokens = b.get("total_tokens", {}).get("mean", 1)
    base_latency = b.get("latency_s", {}).get("mean", 1)
    base_acc = b.get("accuracy", {}).get("mean", 0)

    return {
        "baseline": b,
        "rlm": r,
        "harness_rlm": h,
        "improvements": {
            "rlm_vs_baseline": {
                "accuracy_delta": pct_change(
                    r.get("accuracy", {}).get("mean", 0), base_acc
                ),
                "token_savings_pct": pct_change(
                    r.get("total_tokens", {}).get("mean", 0), base_tokens, lower_is_better=True
                ),
                "latency_delta_pct": pct_change(
                    r.get("latency_s", {}).get("mean", 0), base_latency, lower_is_better=True
                ),
            },
            "harness_vs_baseline": {
                "accuracy_delta": pct_change(
                    h.get("accuracy", {}).get("mean", 0), base_acc
                ),
                "token_savings_pct": pct_change(
                    h.get("total_tokens", {}).get("mean", 0), base_tokens, lower_is_better=True
                ),
                "latency_delta_pct": pct_change(
                    h.get("latency_s", {}).get("mean", 0), base_latency, lower_is_better=True
                ),
            },
            "harness_vs_rlm": {
                "accuracy_delta": pct_change(
                    h.get("accuracy", {}).get("mean", 0),
                    r.get("accuracy", {}).get("mean", 0)
                ),
                "token_savings_pct": pct_change(
                    h.get("total_tokens", {}).get("mean", 0),
                    r.get("total_tokens", {}).get("mean", 1),
                    lower_is_better=True
                ),
            },
        }
    }
