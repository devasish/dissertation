"""
System 2 — Official RLM Processor (Zhang et al. arXiv:2512.24601).

Uses the official `rlms` library (pip install rlms) with a Gemini backend.
The DataSource is exposed to the REPL as Python-callable custom tools, so the
model writes Python code to query, search, and retrieve data iteratively.

DataSource and LLMBackend are pluggable — default to ecommerce + Gemini.
"""

from __future__ import annotations
import time

from src.config import GEMINI_API_KEY, GEMINI_MODEL, RLM_MAX_STEPS
from src.core.datasource import DataSource
from src.core.llm_backend import LLMBackend


def _default_datasource() -> DataSource:
    from src.datasources.catalog_source import CatalogSource
    return CatalogSource()


def _build_datasource_tools(ds: DataSource) -> dict:
    """
    Convert a DataSource's command interface into a custom_tools dict for the
    official RLM library.  Each command becomes a Python-callable function that
    the model can invoke directly from its REPL code blocks.
    """

    def execute_command(command: str, **params) -> str:
        """
        Execute a DataSource command and return its text output.
        Use list_commands() to see what commands are available.
        """
        result = ds.execute_command(command.upper(), params)
        return result.output

    def list_commands() -> str:
        """Return documentation for all available DataSource commands."""
        return ds.get_commands_prompt()

    def get_summary() -> dict:
        """Return summary statistics for the current data source."""
        return ds.summary_stats()

    return {
        "execute_command": {
            "tool": execute_command,
            "description": (
                f"Execute a {ds.name} data command. "
                "Signature: execute_command(command: str, **params) -> str. "
                "Call list_commands() first to see available commands and their params."
            ),
        },
        "list_commands": {
            "tool": list_commands,
            "description": (
                f"List all available {ds.name} commands with their parameters "
                "and return value descriptions."
            ),
        },
        "get_summary": {
            "tool": get_summary,
            "description": (
                f"Return high-level statistics about the {ds.name} data source "
                "(e.g. total products, file count, page count)."
            ),
        },
    }


def _build_system_prompt(ds: DataSource) -> str:
    """Build a domain-aware system prompt that extends the RLM default."""
    from rlm.utils.prompts import RLM_SYSTEM_PROMPT
    base = RLM_SYSTEM_PROMPT

    domain_note = (
        f"\n\n## Domain: {ds.name}\n"
        f"You are answering queries about: {ds.description}\n"
        "The `context` variable in the REPL contains an overview of the data. "
        "Use `execute_command(command, **params)` to retrieve specific data — "
        "do NOT answer from memory or prior training. "
        "Call `list_commands()` on the first turn to see what commands are available."
    )
    # Insert before the {custom_tools_section} placeholder so it appears in the
    # final rendered prompt.
    return base.replace("{custom_tools_section}", "{custom_tools_section}" + domain_note)


def answer(
    query: str,
    max_steps: int | None = None,
    data_source: DataSource | None = None,
    llm_backend: LLMBackend | None = None,
) -> dict:
    """
    Answer a query using the official RLM library (rlms).

    The model iteratively writes Python code in the REPL, calling
    execute_command() to fetch data from the DataSource, until it
    sets answer["ready"] = True.

    Args:
        query: Natural-language question.
        max_steps: Max REPL iterations (default: RLM_MAX_STEPS from config).
        data_source: DataSource to query; defaults to CatalogSource.
        llm_backend: Unused (Gemini is always used for the official RLM).
            Kept for API compatibility with the other answer() functions.
    """
    from rlm import RLM

    ds = data_source or _default_datasource()
    steps = max_steps if max_steps is not None else RLM_MAX_STEPS

    rlm = RLM(
        backend="gemini",
        backend_kwargs={
            "model_name": GEMINI_MODEL,
            "api_key": GEMINI_API_KEY,
        },
        environment="local",
        max_iterations=steps,
        custom_tools=_build_datasource_tools(ds),
        custom_system_prompt=_build_system_prompt(ds),
        verbose=False,
    )

    # context = full data overview (goes into REPL `context` variable)
    # root_prompt = the actual query (shown in the first user message)
    context_payload = ds.get_full_context()

    start = time.perf_counter()
    input_tokens = output_tokens = 0
    try:
        result = rlm.completion(
            prompt=context_payload,
            root_prompt=query,
        )
        answer_text = result.response
        usage = result.usage_summary
        input_tokens = usage.total_input_tokens
        output_tokens = usage.total_output_tokens
    except Exception as e:
        answer_text = f"[ERROR] {e}"
    latency = time.perf_counter() - start

    return {
        "answer": answer_text,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": input_tokens + output_tokens,
        "latency_s": round(latency, 2),
        "model": GEMINI_MODEL,
        "system": "rlm_official",
        "steps": steps,
        "datasource": ds.name,
    }


def run_benchmark(
    questions: list,
    verbose: bool = False,
    data_source: DataSource | None = None,
    llm_backend: LLMBackend | None = None,
) -> list[dict]:
    ds = data_source or _default_datasource()
    results = []
    for q in questions:
        if verbose:
            print(f"  [RLM-Official] {q.qid}: {q.question[:60]}…")
        result = answer(q.question, data_source=ds, llm_backend=llm_backend)
        result["qid"] = q.qid
        if hasattr(q, "key_terms"):
            from src.data.benchmark import score_answer as _legacy_score
            result["accuracy"] = _legacy_score(q, result["answer"])
        elif hasattr(q, "keywords"):
            result["accuracy"] = q.score(result["answer"])
        else:
            result["accuracy"] = 0.0
        results.append(result)
    return results
