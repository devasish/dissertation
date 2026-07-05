"""
Harness Component 1 — Loop Detector.

Detects when the RLM is issuing a command it has already issued,
which signals an infinite recursion or redundant processing loop.

Uses Jaccard similarity over command tokens to detect near-duplicate commands.
This is a novel contribution: no existing RLM work has formalised loop detection.

Reference: analogous to OS-level deadlock prevention for concurrent processes
(cited in "Agent Harness for LLM Agents: A Survey", Preprints.org, 2026).
"""

from __future__ import annotations
import re
from dataclasses import dataclass


@dataclass
class LoopDetectionEvent:
    command: str
    params: dict
    similar_to_step: int
    similarity: float
    action_taken: str   # "BLOCKED" | "WARNED"


def _tokenize(text: str) -> set[str]:
    """Normalize and tokenize a string for Jaccard comparison."""
    text = text.lower()
    text = re.sub(r'[^\w\s]', ' ', text)
    return set(text.split())


def _jaccard(set_a: set, set_b: set) -> float:
    if not set_a and not set_b:
        return 1.0
    union = set_a | set_b
    if not union:
        return 0.0
    return len(set_a & set_b) / len(union)


def _command_signature(command: str, params: dict) -> str:
    """Create a string signature for a command + params pair."""
    param_str = " ".join(f"{k}={v}" for k, v in sorted(params.items()))
    return f"{command} {param_str}"


class LoopDetector:
    """
    Maintains a history of issued commands and detects loops.

    A loop is detected when:
    - The exact same command+params is issued again (exact loop), OR
    - A sufficiently similar command+params is issued again (fuzzy loop)
    """

    def __init__(self, similarity_threshold: float = 0.90):
        self.threshold = similarity_threshold
        self._history: list[tuple[str, str, set[str]]] = []  # (command, signature, token_set)
        self.events: list[LoopDetectionEvent] = []

    def check(self, command: str, params: dict) -> tuple[bool, float, int]:
        """
        Check if this command is a loop.

        Returns:
            (is_loop, similarity_score, matched_step_index)
            matched_step_index is 0-based; -1 if no loop
        """
        sig = _command_signature(command, params)
        tokens = _tokenize(sig)

        for i, (_, prev_sig, prev_tokens) in enumerate(self._history):
            # Exact match
            if sig == prev_sig:
                event = LoopDetectionEvent(command, params, i + 1, 1.0, "BLOCKED")
                self.events.append(event)
                return True, 1.0, i

            # Fuzzy match via Jaccard
            sim = _jaccard(tokens, prev_tokens)
            if sim >= self.threshold:
                event = LoopDetectionEvent(command, params, i + 1, sim, "BLOCKED")
                self.events.append(event)
                return True, sim, i

        # No loop — register this command
        self._history.append((command, sig, tokens))
        return False, 0.0, -1

    def register(self, command: str, params: dict) -> None:
        """Explicitly register a command without checking (used for ANSWER)."""
        sig = _command_signature(command, params)
        tokens = _tokenize(sig)
        self._history.append((command, sig, tokens))

    def history_count(self) -> int:
        return len(self._history)

    def loop_count(self) -> int:
        return len(self.events)

    def get_report(self) -> list[dict]:
        return [
            {
                "command": e.command,
                "similar_to_step": e.similar_to_step,
                "similarity": e.similarity,
                "action": e.action_taken,
            }
            for e in self.events
        ]
