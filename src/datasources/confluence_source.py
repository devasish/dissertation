"""
DataSource for Confluence-style documentation pages.

Accepts pages as:
  - Pre-downloaded markdown / text files  ({"file_path": "..."})
  - Inline string content                 ({"title": "...", "content": "..."})

Commands:
  INDEX   — list all pages with title, word count, and ID
  SEARCH  — keyword search across all page content
  READ    — read a full page by ID or title substring
  FILTER  — filter pages by tag or title keyword
  ANSWER  — final answer
"""

from __future__ import annotations
from pathlib import Path
from src.core.datasource import DataSource, CommandResult


class ConfluenceSource(DataSource):
    """
    Knowledge-base data source backed by Confluence-exported pages.

    Args:
        pages: list of page dicts.  Each dict must have:
               - 'title' (str, optional — inferred from filename)
               - 'file_path' (str) OR 'content' (str)
               - 'tags' (list[str], optional)
        label: display name for the UI.
    """

    def __init__(self, pages: list[dict], label: str = "Confluence Knowledge Base"):
        self._label = label
        self._pages: list[dict] = []
        for raw in pages:
            page = self._load_page(raw, len(self._pages))
            self._pages.append(page)

    # ── DataSource interface ─────────────────────────────────────────────────

    @property
    def name(self) -> str:
        return self._label

    @property
    def description(self) -> str:
        return (
            f"a Confluence knowledge base ({len(self._pages)} pages: {self._label}). "
            "Use commands to list, search, and read documentation pages."
        )

    def get_full_context(self) -> str:
        parts = []
        for page in self._pages:
            parts.append(f"=== [{page['id']}] {page['title']} ===\n{page['content']}")
        return "\n\n---\n\n".join(parts)

    def get_commands_prompt(self) -> str:
        return (
            "AVAILABLE COMMANDS (one JSON object per response, no extra text):\n\n"
            '1. INDEX — list all pages with IDs and word counts\n'
            '   {"command": "INDEX", "params": {}, "reasoning": "..."}\n\n'
            '2. SEARCH — find pages containing a keyword\n'
            '   {"command": "SEARCH", "params": {"keyword": "API design"}, "reasoning": "..."}\n\n'
            '3. READ — read a full page by ID or title\n'
            '   {"command": "READ", "params": {"page_id": "PAGE003"}, "reasoning": "..."}\n'
            '   {"command": "READ", "params": {"title": "authentication"}, "reasoning": "..."}\n\n'
            '4. FILTER — filter pages by tag or title keyword\n'
            '   {"command": "FILTER", "params": {"tag": "api"}, "reasoning": "..."}\n'
            '   {"command": "FILTER", "params": {"title_keyword": "design"}, "reasoning": "..."}\n\n'
            '5. ANSWER — final answer\n'
            '   {"command": "ANSWER", "params": {"answer": "..."}, "reasoning": "..."}\n\n'
            f"Pages: {len(self._pages)} | Label: {self._label}"
        )

    def available_commands(self) -> list[str]:
        return ["INDEX", "SEARCH", "READ", "FILTER", "ANSWER"]

    def execute_command(self, command: str, params: dict) -> CommandResult:
        cmd = command.upper()
        try:
            if cmd == "INDEX":
                output = self._format_index()
            elif cmd == "SEARCH":
                output = self._search(params.get("keyword", ""))
            elif cmd == "READ":
                output = self._read_page(
                    page_id=params.get("page_id"),
                    title_kw=params.get("title"),
                )
            elif cmd == "FILTER":
                output = self._filter(
                    tag=params.get("tag"),
                    title_kw=params.get("title_keyword"),
                )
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
        return {
            "total_pages": len(self._pages),
            "total_words": sum(len(p["content"].split()) for p in self._pages),
            "tags": sorted({t for p in self._pages for t in p.get("tags", [])}),
        }

    # ── Internal ─────────────────────────────────────────────────────────────

    @staticmethod
    def _load_page(raw: dict, idx: int) -> dict:
        page_id = raw.get("id", f"PAGE{idx+1:03d}")
        tags = raw.get("tags", [])

        if "file_path" in raw:
            fp = Path(raw["file_path"]).expanduser()
            content = fp.read_text(errors="replace") if fp.exists() else f"[File not found: {fp}]"
            title = raw.get("title", fp.stem.replace("_", " ").replace("-", " ").title())
        else:
            content = raw.get("content", "")
            title = raw.get("title", f"Page {idx + 1}")

        return {"id": page_id, "title": title, "content": content, "tags": tags}

    def _format_index(self) -> str:
        lines = [f"CONFLUENCE INDEX — {len(self._pages)} pages\n"]
        lines.append(f"{'ID':<10} {'Title':<45} {'Words':>6}  Tags")
        lines.append("-" * 75)
        for page in self._pages:
            words = len(page["content"].split())
            tags_str = ", ".join(page["tags"]) or "—"
            lines.append(f"{page['id']:<10} {page['title']:<45} {words:>6}  {tags_str}")
        return "\n".join(lines)

    def _search(self, keyword: str) -> str:
        if not keyword:
            return "SEARCH requires a keyword."
        kw = keyword.lower()
        results = []
        for page in self._pages:
            lines = page["content"].splitlines()
            hits = [(i + 1, l.strip()) for i, l in enumerate(lines) if kw in l.lower()]
            if hits:
                results.append((page, hits[:4]))

        if not results:
            return f"No pages contain '{keyword}'."
        out = [f"Found '{keyword}' in {len(results)} page(s):"]
        for page, hits in results:
            out.append(f"\n[{page['id']}] {page['title']}:")
            for lineno, text in hits:
                out.append(f"  L{lineno}: {text[:120]}")
        return "\n".join(out)

    def _read_page(self, page_id: str | None, title_kw: str | None) -> str:
        page = None
        if page_id:
            page = next((p for p in self._pages if p["id"].upper() == page_id.upper()), None)
        elif title_kw:
            kw = title_kw.lower()
            page = next((p for p in self._pages if kw in p["title"].lower()), None)

        if page is None:
            return (
                f"Page not found (page_id={page_id!r}, title={title_kw!r}). "
                "Use INDEX to see available pages."
            )
        return f"=== [{page['id']}] {page['title']} ===\n{page['content']}"

    def _filter(self, tag: str | None, title_kw: str | None) -> str:
        filtered = self._pages
        if tag:
            filtered = [p for p in filtered if tag.lower() in [t.lower() for t in p["tags"]]]
        if title_kw:
            kw = title_kw.lower()
            filtered = [p for p in filtered if kw in p["title"].lower()]
        if not filtered:
            return "No pages matched the filter."
        out = [f"Matched {len(filtered)} page(s):"]
        for page in filtered:
            words = len(page["content"].split())
            tags_str = ", ".join(page["tags"]) or "—"
            out.append(f"  [{page['id']}] {page['title']} ({words} words) | tags: {tags_str}")
        return "\n".join(out)
