"""
Abstract DataSource — the content layer every use case must implement.

Any domain (ecommerce catalog, codebase repos, Confluence pages, …) plugs in
here.  The RLM inference loop, harness, and baseline LLM are all written
against this interface — they never import catalog-specific code directly.
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class CommandResult:
    """Result of one REPL command execution."""
    success: bool
    output: str
    command: str
    params: dict = field(default_factory=dict)


class DataSource(ABC):

    @property
    @abstractmethod
    def name(self) -> str:
        """Short display name, e.g. 'Product Catalog'."""

    @property
    @abstractmethod
    def description(self) -> str:
        """One sentence injected into the RLM system prompt."""

    @abstractmethod
    def get_full_context(self) -> str:
        """All content as one string — used by the baseline LLM (context stuffing)."""

    @abstractmethod
    def get_commands_prompt(self) -> str:
        """Prompt fragment listing the available REPL commands with examples."""

    @abstractmethod
    def execute_command(self, command: str, params: dict) -> CommandResult:
        """Execute a named command and return a CommandResult."""

    @abstractmethod
    def available_commands(self) -> list[str]:
        """Uppercase command names this source handles, e.g. ['INDEX','SEARCH','READ']."""

    def summary_stats(self) -> dict:
        """Optional: return display stats for the UI sidebar."""
        return {}
