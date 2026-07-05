"""
OpenAI backend (GPT-4o, GPT-4o-mini, etc.).

Install: pip install openai tiktoken
Set:     OPENAI_API_KEY in .env
"""

from __future__ import annotations
from typing import Any
from src.core.llm_backend import LLMBackend


class OpenAIBackend(LLMBackend):

    def __init__(self, model_id: str = "gpt-4o", api_key: str | None = None):
        self._model_id = model_id
        try:
            import openai as _oai
            import os
            key = api_key or os.getenv("OPENAI_API_KEY", "")
            self._client = _oai.OpenAI(api_key=key)
        except ImportError:
            raise RuntimeError("OpenAI backend requires: pip install openai")

    @property
    def model_id(self) -> str:
        return self._model_id

    def generate(
        self,
        contents: Any,
        temperature: float = 0.1,
        max_output_tokens: int = 4096,
    ) -> str:
        response = self._client.chat.completions.create(
            model=self._model_id,
            messages=contents,
            temperature=temperature,
            max_tokens=max_output_tokens,
        )
        return response.choices[0].message.content or ""

    def count_tokens(self, contents: Any) -> int:
        try:
            import tiktoken
            enc = tiktoken.encoding_for_model(self._model_id)
            text = (
                " ".join(m.get("content", "") for m in contents)
                if isinstance(contents, list)
                else str(contents)
            )
            return len(enc.encode(text))
        except Exception:
            return max(1, len(str(contents)) // 4)

    def build_contents(self, conversation: list[dict]) -> list[dict]:
        # Convert {role, parts:[str]} → OpenAI {role, content: str}
        return [{"role": m["role"], "content": m["parts"][0]} for m in conversation]
