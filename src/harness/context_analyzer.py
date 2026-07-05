"""
CAHF Component — Context Analyzer.

Computes the Context Rot Index (CRI), a novel composite metric that
quantifies information degradation during RLM execution.

Formula:
    CRI = α·ΔAccuracy + β·LoopRatio + γ·RedundancyRatio   ∈ [0, 1]

    ΔAccuracy       = 1 − keyword_accuracy_score   (information loss)
    LoopRatio       = detected_loops / max_steps   (execution waste)
    RedundancyRatio = cache_hits / total_commands  (context bloat)

Default weights: α=0.50, β=0.30, γ=0.20  (constraint: α+β+γ = 1.0).

Interpretation:
    CRI < 0.30  →  low rot    (healthy execution)
    0.30 ≤ CRI < 0.60  →  moderate rot   (monitor)
    CRI ≥ 0.60  →  high rot  (intervention required)

Two computation modes:
  - compute()         : post-hoc, full CRI once accuracy is known
  - compute_running() : mid-query partial CRI (accuracy term excluded)
"""

from __future__ import annotations
from dataclasses import dataclass


@dataclass
class CRIResult:
    cri: float
    delta_accuracy: float
    loop_ratio: float
    redundancy_ratio: float
    alpha: float
    beta: float
    gamma: float
    interpretation: str   # "low" | "moderate" | "high"

    def to_dict(self) -> dict:
        return {
            "cri": round(self.cri, 4),
            "components": {
                "delta_accuracy": round(self.delta_accuracy, 4),
                "loop_ratio": round(self.loop_ratio, 4),
                "redundancy_ratio": round(self.redundancy_ratio, 4),
            },
            "weights": {
                "alpha": self.alpha,
                "beta": self.beta,
                "gamma": self.gamma,
            },
            "interpretation": self.interpretation,
        }


def _clamp(v: float) -> float:
    return min(1.0, max(0.0, v))


def _interpret(cri: float) -> str:
    if cri < 0.30:
        return "low"
    if cri < 0.60:
        return "moderate"
    return "high"


class ContextAnalyzer:
    """
    Measures context rot at every step of CAHF execution.

    One instance per query; maintains a running CRI history for
    the AdaptivePlanner to monitor.
    """

    def __init__(
        self,
        alpha: float = 0.50,
        beta: float = 0.30,
        gamma: float = 0.20,
    ) -> None:
        if abs(alpha + beta + gamma - 1.0) > 1e-9:
            raise ValueError("CRI weights must sum to 1.0")
        self.alpha = alpha
        self.beta = beta
        self.gamma = gamma
        self._running_history: list[float] = []

    # ------------------------------------------------------------------
    # Post-hoc (full) CRI — call after query completes with final accuracy
    # ------------------------------------------------------------------

    def compute(
        self,
        accuracy_score: float,
        loop_count: int,
        max_steps: int,
        cache_hits: int,
        total_commands: int,
    ) -> CRIResult:
        """
        Full CRI computation.  Requires the final keyword accuracy score
        so it can only be called after the query answer is evaluated.

        Arguments
        ---------
        accuracy_score   : keyword overlap score ∈ [0, 1]
        loop_count       : number of loop events detected by LoopDetector
        max_steps        : execution step budget for this query
        cache_hits       : total ResultCache hits during the query
        total_commands   : total commands issued (including ANSWER)
        """
        delta_acc = _clamp(1.0 - accuracy_score)
        loop_ratio = _clamp(loop_count / max(max_steps, 1))
        redundancy_ratio = _clamp(cache_hits / max(total_commands, 1))

        cri = _clamp(
            self.alpha * delta_acc
            + self.beta * loop_ratio
            + self.gamma * redundancy_ratio
        )

        return CRIResult(
            cri=round(cri, 4),
            delta_accuracy=round(delta_acc, 4),
            loop_ratio=round(loop_ratio, 4),
            redundancy_ratio=round(redundancy_ratio, 4),
            alpha=self.alpha,
            beta=self.beta,
            gamma=self.gamma,
            interpretation=_interpret(cri),
        )

    # ------------------------------------------------------------------
    # Running (partial) CRI — call mid-query at each step
    # ------------------------------------------------------------------

    def compute_running(
        self,
        loop_count: int,
        steps_so_far: int,
        cache_hits: int,
        total_commands: int,
    ) -> float:
        """
        Partial CRI estimate usable during query execution when the
        final accuracy score is not yet known.

        The accuracy (alpha) term is excluded; the remaining beta and gamma
        weights are renormalized so the result stays ∈ [0, 1].
        """
        loop_ratio = _clamp(loop_count / max(steps_so_far, 1))
        redundancy_ratio = _clamp(cache_hits / max(total_commands, 1))

        denom = self.beta + self.gamma
        running = _clamp(
            (self.beta * loop_ratio + self.gamma * redundancy_ratio) / denom
        )
        self._running_history.append(round(running, 4))
        return running

    def running_history(self) -> list[float]:
        """History of per-step running CRI values (for diagnostics)."""
        return list(self._running_history)

    def peak_running_cri(self) -> float:
        return max(self._running_history, default=0.0)
