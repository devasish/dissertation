"""
Use-case session factory.

Reads YAML config files from the  usecases/  directory at the project root
and instantiates the matching DataSource + LLMBackend pair.

A UseCaseSession is the single object passed through the whole RLM stack
(baseline, rlm, harness) to keep all usecase-specific state together.
"""

from __future__ import annotations
import json
from dataclasses import dataclass, field
from pathlib import Path

try:
    import yaml as _yaml
    _HAS_YAML = True
except ImportError:
    _HAS_YAML = False

from src.core.datasource import DataSource
from src.core.llm_backend import LLMBackend


@dataclass
class BenchmarkQuestion:
    qid: str
    question: str
    keywords: list[str] = field(default_factory=list)
    category: str = "general"

    def score(self, answer: str) -> float:
        if not self.keywords:
            return 0.5  # no ground truth → neutral score
        a = answer.lower()
        matched = sum(1 for kw in self.keywords if kw.lower() in a)
        return round(matched / len(self.keywords), 3)


@dataclass
class UseCaseSession:
    usecase_id: str
    name: str
    data_source: DataSource
    llm_backend: LLMBackend
    benchmark: list[BenchmarkQuestion] = field(default_factory=list)
    description: str = ""

    def score_answer(self, question: BenchmarkQuestion, answer: str) -> float:
        return question.score(answer)


# ── Public helpers ────────────────────────────────────────────────────────────

def load_session(usecase_id: str, config_dir: str | None = None) -> UseCaseSession:
    """Load a use-case session from its YAML config file."""
    cfg_dir = Path(config_dir) if config_dir else _default_config_dir()
    cfg_path = cfg_dir / f"{usecase_id}.yaml"

    if not cfg_path.exists():
        raise FileNotFoundError(
            f"No config found for usecase '{usecase_id}' at {cfg_path}"
        )

    if not _HAS_YAML:
        raise RuntimeError("PyYAML required: pip install pyyaml")

    with cfg_path.open() as fh:
        cfg = _yaml.safe_load(fh)

    data_source = _build_datasource(cfg.get("data_source", {}))
    llm_backend = _build_llm_backend(cfg.get("llm", {}))
    benchmark = _load_benchmark(cfg.get("benchmark", {}), cfg_dir.parent)

    return UseCaseSession(
        usecase_id=cfg.get("usecase_id", usecase_id),
        name=cfg.get("name", usecase_id),
        description=cfg.get("description", ""),
        data_source=data_source,
        llm_backend=llm_backend,
        benchmark=benchmark,
    )


def build_session(
    data_source: DataSource,
    llm_backend: LLMBackend,
    name: str = "Custom",
    benchmark: list[BenchmarkQuestion] | None = None,
) -> UseCaseSession:
    """Build a session directly from objects (no YAML required)."""
    return UseCaseSession(
        usecase_id="custom",
        name=name,
        data_source=data_source,
        llm_backend=llm_backend,
        benchmark=benchmark or [],
    )


def list_usecases(config_dir: str | None = None) -> list[dict]:
    """List all YAML configs found in the usecases directory."""
    if not _HAS_YAML:
        return []
    cfg_dir = Path(config_dir) if config_dir else _default_config_dir()
    result = []
    for yaml_file in sorted(cfg_dir.glob("*.yaml")):
        try:
            with yaml_file.open() as fh:
                cfg = _yaml.safe_load(fh)
            result.append({
                "id": yaml_file.stem,
                "name": cfg.get("name", yaml_file.stem),
                "description": cfg.get("description", ""),
            })
        except Exception:
            pass
    return result


def default_session() -> UseCaseSession:
    """Return the default ecommerce+gemini session (no config file needed)."""
    from src.datasources.catalog_source import CatalogSource
    from src.llm_backends.gemini_backend import GeminiBackend
    from src.data.benchmark import BENCHMARK  # existing benchmark.py
    bq = [
        BenchmarkQuestion(qid=q.qid, question=q.question,
                          keywords=getattr(q, "key_terms", []),
                          category=getattr(q, "category", "general"))
        for q in BENCHMARK
    ]
    return UseCaseSession(
        usecase_id="ecommerce",
        name="Flipkart Product Catalog QA",
        description="Default use case — ecommerce catalog QA with keyword-based benchmark.",
        data_source=CatalogSource(),
        llm_backend=GeminiBackend(),
        benchmark=bq,
    )


# ── Builders ─────────────────────────────────────────────────────────────────

def _default_config_dir() -> Path:
    return Path(__file__).parent.parent.parent / "usecases"


def _build_datasource(cfg: dict) -> DataSource:
    ds_type = cfg.get("type", "catalog")

    if ds_type == "catalog":
        from src.datasources.catalog_source import CatalogSource
        return CatalogSource()

    if ds_type == "codebase":
        from src.datasources.codebase_source import CodebaseSource
        return CodebaseSource(
            paths=cfg.get("paths", ["."]),
            include_extensions=cfg.get("include_extensions"),
            exclude_dirs=cfg.get("exclude_dirs"),
            chunk_lines=cfg.get("chunk_lines", 100),
            label=cfg.get("label"),
        )

    if ds_type == "confluence":
        from src.datasources.confluence_source import ConfluenceSource
        return ConfluenceSource(
            pages=cfg.get("pages", []),
            label=cfg.get("label", "Confluence Knowledge Base"),
        )

    raise ValueError(f"Unknown datasource type: '{ds_type}'. Use: catalog, codebase, confluence")


def _build_llm_backend(cfg: dict) -> LLMBackend:
    provider = cfg.get("provider", "gemini")
    model = cfg.get("model")
    api_key = cfg.get("api_key")

    if provider == "gemini":
        from src.llm_backends.gemini_backend import GeminiBackend
        return GeminiBackend(model_id=model, api_key=api_key)

    if provider == "openai":
        from src.llm_backends.openai_backend import OpenAIBackend
        return OpenAIBackend(model_id=model or "gpt-4o", api_key=api_key)

    raise ValueError(f"Unknown LLM provider: '{provider}'. Use: gemini, openai")


def _load_benchmark(cfg: dict, root: Path) -> list[BenchmarkQuestion]:
    questions_file = cfg.get("questions_file")
    if not questions_file:
        return []
    fp = root / questions_file
    if not fp.exists():
        return []
    with fp.open() as fh:
        raw = json.load(fh)
    return [
        BenchmarkQuestion(
            qid=q["qid"],
            question=q["question"],
            keywords=q.get("keywords", []),
            category=q.get("category", "general"),
        )
        for q in raw
    ]
