"""
Generic REPL execution environment.

Delegates every command to the configured DataSource.
The only REPL-level concern is maintaining the execution trace for
observability (Streamlit trace tab, harness event log).

Implements the core RLM idea from Zhang et al. (arXiv:2512.24601):
the model treats input as an external environment and iteratively reads
portions of it through structured API calls.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional

from src.core.datasource import DataSource, CommandResult


@dataclass
class TraceEntry:
    step: int
    command: str
    params: dict
    output_preview: str   # first 300 chars
    success: bool
    cached: bool = False


class REPLEnvironment:
    """Stateful command executor — one instance per query."""

    def __init__(self, data_source: DataSource):
        self.data_source = data_source
        self._history: list[TraceEntry] = []

    def execute(
        self,
        command: str,
        params: dict,
        cached_output: Optional[str] = None,
    ) -> CommandResult:
        cmd = command.upper().strip()
        step = len(self._history) + 1

        if cached_output is not None:
            result = CommandResult(True, cached_output, cmd, params)
            self._history.append(TraceEntry(step, cmd, params, cached_output[:300], True, cached=True))
            return result

        if cmd == "ANSWER":
            output = params.get("answer", "")
            result = CommandResult(True, output, cmd, params)
        else:
            result = self.data_source.execute_command(cmd, params)

        self._history.append(
            TraceEntry(step, cmd, params, result.output[:300], result.success, cached=False)
        )
        return result

    def get_trace(self) -> list[dict]:
        return [
            {
                "step": e.step,
                "command": e.command,
                "params": e.params,
                "output_preview": e.output_preview + (
                    "…" if len(e.output_preview) == 300 else ""
                ),
                "success": e.success,
                "cached": e.cached,
            }
            for e in self._history
        ]
