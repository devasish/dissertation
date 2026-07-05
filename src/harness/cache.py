"""
Harness Component 2 — Result Cache.

Stores the results of previously executed REPL commands so that
if the same command is issued again, the cached result is returned
without re-executing (saving tokens and latency).

Analogous to memoisation in recursive algorithms.
"""

from __future__ import annotations
from dataclasses import dataclass, field
import time


@dataclass
class CacheEntry:
    command: str
    params: dict
    output: str
    created_at: float = field(default_factory=time.time)
    hits: int = 0


class ResultCache:
    """
    LRU-style cache for RLM command results.
    Keys are (command, frozenset of params items).
    """

    def __init__(self, max_size: int = 50):
        self.max_size = max_size
        self._store: dict[str, CacheEntry] = {}
        self._hits = 0
        self._misses = 0

    def _make_key(self, command: str, params: dict) -> str:
        sorted_params = sorted((str(k), str(v)) for k, v in params.items())
        return f"{command}||{'|'.join(f'{k}={v}' for k,v in sorted_params)}"

    def get(self, command: str, params: dict) -> str | None:
        key = self._make_key(command, params)
        if key in self._store:
            entry = self._store[key]
            entry.hits += 1
            self._hits += 1
            return entry.output
        self._misses += 1
        return None

    def put(self, command: str, params: dict, output: str) -> None:
        key = self._make_key(command, params)
        if len(self._store) >= self.max_size:
            # Evict the entry with fewest hits (simple eviction)
            lru_key = min(self._store, key=lambda k: self._store[k].hits)
            del self._store[lru_key]
        self._store[key] = CacheEntry(command, params, output)

    @property
    def hits(self) -> int:
        return self._hits

    @property
    def misses(self) -> int:
        return self._misses

    @property
    def size(self) -> int:
        return len(self._store)

    def get_stats(self) -> dict:
        total = self._hits + self._misses
        return {
            "hits": self._hits,
            "misses": self._misses,
            "size": self.size,
            "hit_rate": round(self._hits / total, 2) if total > 0 else 0.0,
        }
