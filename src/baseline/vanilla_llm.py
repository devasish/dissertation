"""
System 1 — Vanilla LLM Baseline.
Stuffs the entire data source context into a single prompt.
This is the naive approach that demonstrates context rot.

DataSource and LLMBackend are pluggable — defaults to ecommerce + Gemini.
"""

from __future__ import annotations
import time

from src.core.datasource import DataSource
from src.core.llm_backend import LLMBackend


def _default_datasource() -> DataSource:
    from src.datasources.catalog_source import CatalogSource
    return CatalogSource()


def _default_llm_backend() -> LLMBackend:
    from src.llm_backends.gemini_backend import GeminiBackend
    return GeminiBackend()


def answer(
    query: str,
    context_text: str | None = None,
    model_name: str | None = None,
    data_source: DataSource | None = None,
    llm_backend: LLMBackend | None = None,
) -> dict:
    """Answer by stuffing the full data source context into one prompt."""
    ds = data_source or _default_datasource()
    llm = llm_backend or _default_llm_backend()
    if model_name:
        from src.llm_backends.gemini_backend import GeminiBackend
        if isinstance(llm, GeminiBackend):
            llm = GeminiBackend(model_id=model_name)

    context = context_text or ds.get_full_context()

    system_prompt = (
        f"You are a helpful assistant analyzing {ds.description}.\n"
        "Answer the query using ONLY information from the provided context.\n"
        "Be specific and accurate. If the information is not in the context, say so explicitly."
    )

    prompt = (
        f"{system_prompt}\n\n"
        f"=== CONTEXT: {ds.name} ===\n\n"
        f"{context}\n\n"
        f"=== END OF CONTEXT ===\n\n"
        f"QUERY: {query}\n\n"
        f"Provide a detailed, accurate answer based solely on the context above."
    )

    start = time.perf_counter()
    try:
        contents = llm.build_contents([{"role": "user", "parts": [prompt]}])
        input_tokens = llm.count_tokens(contents)
        answer_text = llm.generate(contents, temperature=0.1, max_output_tokens=1024)
        output_tokens = llm.count_tokens(answer_text)
    except Exception as e:
        answer_text = f"[ERROR] {e}"
        input_tokens = output_tokens = 0
    latency = time.perf_counter() - start

    return {
        "answer": answer_text,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": input_tokens + output_tokens,
        "latency_s": round(latency, 2),
        "model": llm.model_id,
        "system": "vanilla_llm",
        "steps": 1,
        "datasource": ds.name,
    }


def run_benchmark(
    questions: list,
    verbose: bool = False,
    data_source: DataSource | None = None,
    llm_backend: LLMBackend | None = None,
) -> list[dict]:
    from src.data.benchmark import score_answer as _legacy_score
    ds = data_source or _default_datasource()
    llm = llm_backend or _default_llm_backend()
    context = ds.get_full_context()
    results = []
    for q in questions:
        if verbose:
            print(f"  [Baseline] {q.qid}: {q.question[:60]}…")
        result = answer(q.question, context_text=context, data_source=ds, llm_backend=llm)
        result["qid"] = q.qid
        if hasattr(q, "key_terms"):
            result["accuracy"] = _legacy_score(q, result["answer"])
        elif hasattr(q, "keywords"):
            result["accuracy"] = q.score(result["answer"])
        else:
            result["accuracy"] = 0.0
        results.append(result)
    return results
