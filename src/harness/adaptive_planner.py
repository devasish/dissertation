"""
CAHF Component — Adaptive Planner.

Reads the real-time CRI signal from ContextAnalyzer at each step and
emits execution advisories that the Harness applies to adjust strategy.

Advisory taxonomy
-----------------
CONTINUE       — CRI is healthy; proceed normally
BROADEN        — LoopRatio is too high; try different commands
FORCE_CONCLUDE — Budget critical and rot is high; issue ANSWER now
REFRESH        — RedundancyRatio too high; bypass cache for one step

The planner is advisory, not mandatory.  The harness controller decides
how to apply each advisory.  This separation allows future tuning without
changing the inference loop.
"""

from __future__ import annotations
from dataclasses import dataclass
from enum import Enum


class Advisory(str, Enum):
    CONTINUE       = "CONTINUE"
    BROADEN        = "BROADEN"
    FORCE_CONCLUDE = "FORCE_CONCLUDE"
    REFRESH        = "REFRESH"


@dataclass
class PlannerAdvice:
    advisory: Advisory
    reason: str
    hint_message: str   # injected into LLM conversation when intervention needed

    def is_intervention(self) -> bool:
        return self.advisory != Advisory.CONTINUE


class AdaptivePlanner:
    """
    Monitors running CRI per step and advises the harness on execution
    strategy adjustments.

    Priority order (highest to lowest):
      1. FORCE_CONCLUDE — prevent runaway when budget is almost gone
      2. BROADEN        — break loop cycles before they waste more steps
      3. REFRESH        — evict stale cache results causing redundancy
      4. CONTINUE       — no issue detected
    """

    def __init__(
        self,
        cri_high_threshold: float = 0.55,
        loop_ratio_threshold: float = 0.40,
        redundancy_threshold: float = 0.50,
        force_conclude_steps_left: int = 2,
    ) -> None:
        self.cri_high = cri_high_threshold
        self.loop_ratio_threshold = loop_ratio_threshold
        self.redundancy_threshold = redundancy_threshold
        self.force_conclude_steps_left = force_conclude_steps_left
        self._interventions: list[dict] = []

    def advise(
        self,
        running_cri: float,
        steps_remaining: int,
        loop_ratio: float,
        redundancy_ratio: float,
    ) -> PlannerAdvice:
        """
        Emit an advisory for the current step.

        Parameters
        ----------
        running_cri       : partial CRI from ContextAnalyzer.compute_running()
        steps_remaining   : budget left in ExecutionController
        loop_ratio        : loop_count / steps_so_far
        redundancy_ratio  : cache_hits / total_commands
        """
        # Priority 1: critical budget + high rot → force a conclusion
        if steps_remaining <= self.force_conclude_steps_left and running_cri >= self.cri_high:
            return self._record(
                Advisory.FORCE_CONCLUDE,
                f"steps_remaining={steps_remaining}, running_CRI={running_cri:.2f}",
                (
                    "[CAHF — Adaptive Planner] High context rot with almost no budget left. "
                    "Do not issue any more retrieval commands. "
                    "Synthesize what you have collected so far and issue ANSWER immediately."
                ),
            )

        # Priority 2: repetitive commands → broaden retrieval approach
        if loop_ratio >= self.loop_ratio_threshold:
            return self._record(
                Advisory.BROADEN,
                f"LoopRatio={loop_ratio:.2f} ≥ threshold {self.loop_ratio_threshold}",
                (
                    "[CAHF — Adaptive Planner] Repetitive retrieval pattern detected. "
                    "Stop issuing similar commands. Try a completely different command "
                    "or use ANSWER with the information you already have."
                ),
            )

        # Priority 3: high cache redundancy → bypass cache once
        if redundancy_ratio >= self.redundancy_threshold:
            return self._record(
                Advisory.REFRESH,
                f"RedundancyRatio={redundancy_ratio:.2f} ≥ threshold {self.redundancy_threshold}",
                "",   # applied internally; no LLM message needed
            )

        return PlannerAdvice(Advisory.CONTINUE, "CRI within acceptable range", "")

    def _record(self, advisory: Advisory, reason: str, hint: str) -> PlannerAdvice:
        self._interventions.append({
            "advisory": advisory.value,
            "reason": reason,
        })
        return PlannerAdvice(advisory, reason, hint)

    def get_interventions(self) -> list[dict]:
        return list(self._interventions)

    def intervention_count(self) -> int:
        return len(self._interventions)
