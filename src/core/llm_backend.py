"""
Abstract LLM backend — swap Gemini, OpenAI, Anthropic, or any local model
without touching the RLM loop or harness.

Each backend owns:
  - generate()       : call the model and return text
  - count_tokens()   : token count for billing / budget tracking
  - build_contents() : convert the generic conversation list into the
                       provider-specific wire format
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Any


class LLMBackend(ABC):

    @property
    @abstractmethod
    def model_id(self) -> str:
        """Provider + model identifier, e.g. 'gemini-2.5-flash', 'gpt-4o'."""

    @abstractmethod
    def generate(
        self,
        contents: Any,
        temperature: float = 0.1,
        max_output_tokens: int = 4096,
    ) -> str:
        """Generate and return a text response."""

    @abstractmethod
    def count_tokens(self, contents: Any) -> int:
        """Return the token count for the given contents."""

    @abstractmethod
    def build_contents(self, conversation: list[dict]) -> Any:
        """
        Convert [{role: str, parts: [str]}] into the provider wire format.
        The output is opaque to the caller — passed straight back to generate().
        """
