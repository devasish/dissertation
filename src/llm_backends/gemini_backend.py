"""
Gemini backend — wraps the existing src.llm_client module.
This is the default backend used when no LLMBackend is specified.
"""

from __future__ import annotations
from typing import Any
from src.core.llm_backend import LLMBackend
from src import llm_client
from src.config import GEMINI_MODEL


class GeminiBackend(LLMBackend):

    def __init__(self, model_id: str | None = None, api_key: str | None = None):
        self._model_id = model_id or GEMINI_MODEL
        if api_key:
            llm_client.reset_client(api_key)

    @property
    def model_id(self) -> str:
        return self._model_id

    def generate(
        self,
        contents: Any,
        temperature: float = 0.1,
        max_output_tokens: int = 4096,
    ) -> str:
        return llm_client.generate(
            contents,
            model=self._model_id,
            temperature=temperature,
            max_output_tokens=max_output_tokens,
        )

    def count_tokens(self, contents: Any) -> int:
        return llm_client.count_tokens(contents, model=self._model_id)

    def build_contents(self, conversation: list[dict]) -> Any:
        return llm_client.build_contents(conversation)
