"""
Shared Gemini client using the google.genai SDK.
Wraps generate() and count_tokens() for use across all three systems.
"""

from __future__ import annotations
from google import genai
from google.genai import types
from src.config import GEMINI_API_KEY, GEMINI_MODEL

_client: genai.Client | None = None


def get_client() -> genai.Client:
    global _client
    if _client is None:
        if not GEMINI_API_KEY:
            raise RuntimeError("GEMINI_API_KEY not set. Add it to .env")
        _client = genai.Client(api_key=GEMINI_API_KEY)
    return _client


def reset_client(api_key: str) -> None:
    """Re-initialise with a new API key (e.g. entered at runtime in Streamlit)."""
    global _client
    _client = genai.Client(api_key=api_key)


def _extract_text(response) -> str:
    """Safely extract text from a GenerateContentResponse."""
    if response.text is not None:
        return response.text
    # Thinking models may put text in parts
    for candidate in (response.candidates or []):
        parts = getattr(candidate.content, "parts", None) or []
        for part in parts:
            text = getattr(part, "text", None)
            if text:
                return text
    return ""


def generate(
    contents,
    model: str | None = None,
    temperature: float = 0.1,
    max_output_tokens: int = 4096,
) -> str:
    """Generate a response. contents can be a string, list of strings, or messages list."""
    client = get_client()
    model = model or GEMINI_MODEL
    cfg = types.GenerateContentConfig(
        temperature=temperature,
        max_output_tokens=max_output_tokens,
    )
    response = client.models.generate_content(model=model, contents=contents, config=cfg)
    return _extract_text(response)


def count_tokens(contents, model: str | None = None) -> int:
    """Return total token count for the given contents."""
    try:
        client = get_client()
        model = model or GEMINI_MODEL
        result = client.models.count_tokens(model=model, contents=contents)
        return result.total_tokens or 0
    except Exception:
        # Fallback: estimate 4 chars per token
        text = str(contents)
        return max(1, len(text) // 4)


def build_contents(conversation: list[dict]) -> list[dict]:
    """Convert [{role, parts:[str]}] to google.genai contents format."""
    return [
        {"role": m["role"], "parts": [{"text": m["parts"][0]}]}
        for m in conversation
    ]
