"""
Central configuration for the RLM dissertation project.
Loads environment variables and exposes typed config constants.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from project root
_root = Path(__file__).parent.parent
load_dotenv(_root / ".env")

# ── API ──────────────────────────────────────────────────────────────────────
GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

# ── RLM execution limits ─────────────────────────────────────────────────────
RLM_MAX_STEPS: int = 10          # Maximum REPL iterations per query
RLM_MAX_TOKENS: int = 50_000     # Token budget per query (input + output)
RLM_RECURSION_DEPTH: int = 3     # Maximum recursive sub-calls

# ── Harness parameters ───────────────────────────────────────────────────────
HARNESS_LOOP_SIMILARITY_THRESHOLD: float = 0.90  # Jaccard similarity above which a command is flagged as a loop
HARNESS_CACHE_ENABLED: bool = True
HARNESS_STRATEGY_ENABLED: bool = True

# ── Catalog / benchmark ──────────────────────────────────────────────────────
CATALOG_SIZE: int = 50           # Number of products in the synthetic catalog
CATALOG_CHUNK_SIZE: int = 5      # Products per chunk (used by RLM READ command)

# ── Paths ────────────────────────────────────────────────────────────────────
ROOT_DIR: Path = _root
RESULTS_DIR: Path = _root / "results"
DATA_DIR: Path = _root / "data"
RESULTS_DIR.mkdir(exist_ok=True)
