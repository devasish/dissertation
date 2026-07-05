"""
DataSource for one or more source-code repositories.

Supports:
  INDEX  — file tree listing, grouped by extension
  SEARCH — keyword search across all indexed files
  READ   — read a file (with optional line range)
  FILTER — filter files by extension / directory / max_lines
  GREP   — regex search across files
  ANSWER — final answer

Paths are walked eagerly at construction time and stored in a lightweight
index (no file content in memory).  Content is read on demand per command.
"""

from __future__ import annotations
import re
from pathlib import Path
from src.core.datasource import DataSource, CommandResult

_DEFAULT_EXTENSIONS = {
    ".py", ".js", ".ts", ".tsx", ".jsx", ".java", ".go", ".rs",
    ".cpp", ".c", ".h", ".rb", ".php", ".swift", ".kt",
    ".md", ".txt", ".yaml", ".yml", ".json", ".toml", ".ini", ".env.example",
    ".sh", ".dockerfile", ".sql",
}

_DEFAULT_EXCLUDE_DIRS = {
    "node_modules", "__pycache__", ".git", ".svn", "venv", ".venv",
    "dist", "build", "target", ".next", ".nuxt", "coverage", ".pytest_cache",
    ".mypy_cache", ".tox", "eggs", "*.egg-info",
}


class CodebaseSource(DataSource):
    """
    Multi-repo codebase data source.

    Args:
        paths: list of repo root directories to index.
        include_extensions: file extensions to include (with leading dot).
        exclude_dirs: directory names to skip during walk.
        chunk_lines: max lines shown per READ without explicit range.
        label: human-readable label for the UI.
    """

    def __init__(
        self,
        paths: list[str],
        include_extensions: list[str] | None = None,
        exclude_dirs: list[str] | None = None,
        chunk_lines: int = 100,
        label: str | None = None,
    ):
        self._paths = [Path(p).expanduser().resolve() for p in paths]
        self._extensions = set(include_extensions or _DEFAULT_EXTENSIONS)
        self._exclude = set(exclude_dirs or _DEFAULT_EXCLUDE_DIRS)
        self._chunk_lines = chunk_lines
        self._label = label or (", ".join(p.name for p in self._paths))
        self._index: dict[str, dict] = {}
        self._build_index()

    # ── DataSource interface ─────────────────────────────────────────────────

    @property
    def name(self) -> str:
        return f"Codebase: {self._label}"

    @property
    def description(self) -> str:
        return (
            f"a source-code repository ({len(self._index)} files indexed: {self._label}). "
            "Use commands to explore file structure, search for symbols, and read source code."
        )

    def get_full_context(self) -> str:
        total = sum(f["lines"] for f in self._index.values())
        if total > 12_000:
            return (
                f"CODEBASE INDEX ({len(self._index)} files, {total:,} total lines):\n\n"
                + self._format_index()
                + "\n\n[Context too large for full dump — use SEARCH/READ commands.]"
            )
        parts = []
        for rel, info in sorted(self._index.items()):
            try:
                content = Path(info["abs"]).read_text(errors="replace")
                parts.append(f"=== {rel} ===\n{content}")
            except Exception:
                pass
        return "\n\n".join(parts)

    def get_commands_prompt(self) -> str:
        return (
            "AVAILABLE COMMANDS (one JSON object per response, no extra text):\n\n"
            '1. INDEX — list all files grouped by type\n'
            '   {"command": "INDEX", "params": {}, "reasoning": "..."}\n\n'
            '2. SEARCH — find files containing a keyword\n'
            '   {"command": "SEARCH", "params": {"keyword": "authenticate"}, "reasoning": "..."}\n\n'
            '3. READ — read a file (optionally a line range)\n'
            '   {"command": "READ", "params": {"file_path": "src/auth/login.py"}, "reasoning": "..."}\n'
            '   {"command": "READ", "params": {"file_path": "src/auth/login.py", "start_line": 20, "end_line": 60}, "reasoning": "..."}\n\n'
            '4. FILTER — list files by extension or directory\n'
            '   {"command": "FILTER", "params": {"extension": ".py", "directory": "src/"}, "reasoning": "..."}\n\n'
            '5. GREP — regex search across files\n'
            '   {"command": "GREP", "params": {"pattern": "def\\\\s+login", "extension": ".py"}, "reasoning": "..."}\n\n'
            '6. ANSWER — final answer\n'
            '   {"command": "ANSWER", "params": {"answer": "..."}, "reasoning": "..."}\n\n'
            f"Codebase: {len(self._index)} files | Repos: {self._label}"
        )

    def available_commands(self) -> list[str]:
        return ["INDEX", "SEARCH", "READ", "FILTER", "GREP", "ANSWER"]

    def execute_command(self, command: str, params: dict) -> CommandResult:
        cmd = command.upper()
        try:
            if cmd == "INDEX":
                output = self._format_index()
            elif cmd == "SEARCH":
                output = self._search(params.get("keyword", ""))
            elif cmd == "READ":
                output = self._read_file(
                    params.get("file_path", ""),
                    params.get("start_line"),
                    params.get("end_line"),
                )
            elif cmd == "FILTER":
                output = self._filter_files(
                    extension=params.get("extension"),
                    directory=params.get("directory"),
                    max_lines=params.get("max_lines"),
                )
            elif cmd == "GREP":
                output = self._grep(params.get("pattern", ""), params.get("extension"))
            elif cmd == "ANSWER":
                output = params.get("answer", "")
            else:
                return CommandResult(
                    False,
                    f"Unknown command '{command}'. Use: {', '.join(self.available_commands())}",
                    command, params,
                )
            return CommandResult(True, output, command, params)
        except Exception as e:
            return CommandResult(False, f"[ERROR in {command}] {e}", command, params)

    def summary_stats(self) -> dict:
        by_ext: dict = {}
        for info in self._index.values():
            ext = info["ext"]
            by_ext[ext] = by_ext.get(ext, 0) + 1
        return {
            "total_files": len(self._index),
            "total_lines": sum(f["lines"] for f in self._index.values()),
            "repos": [str(p) for p in self._paths],
            "by_extension": by_ext,
        }

    # ── Internal ─────────────────────────────────────────────────────────────

    def _build_index(self) -> None:
        for root in self._paths:
            if not root.exists():
                continue
            for fp in root.rglob("*"):
                if not fp.is_file():
                    continue
                if any(part in self._exclude for part in fp.parts):
                    continue
                if fp.suffix not in self._extensions:
                    continue
                try:
                    lines = fp.read_text(errors="replace").splitlines()
                    # Use path relative to the parent of the repo root so repo name is included
                    rel = str(fp.relative_to(root.parent))
                    self._index[rel] = {
                        "abs": str(fp),
                        "rel": rel,
                        "ext": fp.suffix,
                        "lines": len(lines),
                        "size_kb": round(fp.stat().st_size / 1024, 1),
                    }
                except Exception:
                    pass

    def _format_index(self) -> str:
        by_ext: dict[str, list] = {}
        for rel, info in self._index.items():
            by_ext.setdefault(info["ext"], []).append(info)

        lines = [f"CODEBASE INDEX — {len(self._index)} files across {len(self._paths)} repo(s)\n"]
        for ext in sorted(by_ext):
            files = sorted(by_ext[ext], key=lambda x: x["rel"])
            lines.append(f"\n{ext} ({len(files)} files):")
            for f in files[:50]:
                lines.append(f"  {f['rel']} ({f['lines']} lines, {f['size_kb']} KB)")
            if len(files) > 50:
                lines.append(f"  … and {len(files) - 50} more")
        return "\n".join(lines)

    def _search(self, keyword: str, max_files: int = 20) -> str:
        if not keyword:
            return "SEARCH requires a keyword."
        kw = keyword.lower()
        results = []
        for rel, info in self._index.items():
            try:
                content = Path(info["abs"]).read_text(errors="replace")
                hits = [
                    (i + 1, line.strip())
                    for i, line in enumerate(content.splitlines())
                    if kw in line.lower()
                ]
                if hits:
                    results.append((rel, hits[:5]))
                    if len(results) >= max_files:
                        break
            except Exception:
                pass

        if not results:
            return f"No matches for '{keyword}'."
        out = [f"Found '{keyword}' in {len(results)} file(s):"]
        for rel, hits in results:
            out.append(f"\n{rel}:")
            for lineno, text in hits:
                out.append(f"  L{lineno}: {text[:120]}")
        return "\n".join(out)

    def _read_file(
        self, file_path: str, start_line: int | None, end_line: int | None
    ) -> str:
        if not file_path:
            return "READ requires 'file_path'."

        # Exact match first, then suffix/partial match
        if file_path in self._index:
            info = self._index[file_path]
        else:
            matches = [k for k in self._index if k.endswith(file_path) or file_path in k]
            if not matches:
                return f"File not found: '{file_path}'. Use INDEX to list available files."
            if len(matches) > 1:
                return (
                    f"Ambiguous path '{file_path}'. Matches:\n"
                    + "\n".join(f"  {m}" for m in matches[:10])
                )
            info = self._index[matches[0]]

        try:
            raw_lines = Path(info["abs"]).read_text(errors="replace").splitlines()
        except Exception as e:
            return f"Could not read file: {e}"

        total = len(raw_lines)
        if start_line is not None:
            s = max(0, int(start_line) - 1)
            e = int(end_line) if end_line else min(s + self._chunk_lines, total)
            chunk = raw_lines[s:e]
            header = f"=== {info['rel']} (lines {s+1}–{s+len(chunk)} of {total}) ===\n"
            return header + "\n".join(f"{s+i+1}: {l}" for i, l in enumerate(chunk))

        header = f"=== {info['rel']} ({total} lines) ===\n"
        if total > self._chunk_lines:
            chunk = raw_lines[: self._chunk_lines]
            note = f"\n[Showing first {self._chunk_lines} of {total} lines. Use start_line/end_line for more.]\n"
            return header + "\n".join(f"{i+1}: {l}" for i, l in enumerate(chunk)) + note
        return header + "\n".join(f"{i+1}: {l}" for i, l in enumerate(raw_lines))

    def _filter_files(
        self,
        extension: str | None,
        directory: str | None,
        max_lines: int | None,
    ) -> str:
        ext = (
            extension if extension is None or extension.startswith(".")
            else f".{extension}"
        )
        filtered = {
            rel: info for rel, info in self._index.items()
            if (ext is None or info["ext"] == ext)
            and (directory is None or directory in rel)
            and (max_lines is None or info["lines"] <= max_lines)
        }
        if not filtered:
            return "No files matched the filter."
        out = [f"Matched {len(filtered)} file(s):"]
        for rel, info in sorted(filtered.items()):
            out.append(f"  {rel} ({info['lines']} lines, {info['size_kb']} KB)")
        return "\n".join(out)

    def _grep(self, pattern: str, extension: str | None) -> str:
        if not pattern:
            return "GREP requires a 'pattern'."
        try:
            compiled = re.compile(pattern, re.IGNORECASE)
        except re.error as e:
            return f"Invalid regex: {e}"

        ext = (
            extension if extension is None or extension.startswith(".")
            else f".{extension}"
        )
        results = []
        for rel, info in self._index.items():
            if ext and info["ext"] != ext:
                continue
            try:
                lines = Path(info["abs"]).read_text(errors="replace").splitlines()
                hits = [(i + 1, l.strip()) for i, l in enumerate(lines) if compiled.search(l)]
                if hits:
                    results.append((rel, hits[:4]))
            except Exception:
                pass

        if not results:
            return f"No matches for pattern '{pattern}'."
        out = [f"GREP '{pattern}': matched {len(results)} file(s):"]
        for rel, hits in results[:25]:
            out.append(f"\n{rel}:")
            for lineno, text in hits:
                out.append(f"  L{lineno}: {text[:120]}")
        return "\n".join(out)
