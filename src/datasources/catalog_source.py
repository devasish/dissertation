"""
DataSource implementation for the Flipkart-style ecommerce product catalog.
Wraps the existing src.data.catalog module unchanged.
"""

from __future__ import annotations
from src.core.datasource import DataSource, CommandResult
import src.data.catalog as _cat


class CatalogSource(DataSource):

    @property
    def name(self) -> str:
        return "Flipkart Product Catalog"

    @property
    def description(self) -> str:
        return "a 50-product Flipkart-style ecommerce catalog across 8 categories"

    def get_full_context(self) -> str:
        return _cat.get_catalog_as_text()

    def get_commands_prompt(self) -> str:
        return (
            "AVAILABLE COMMANDS (one JSON object per response, no extra text):\n\n"
            '1. INDEX — view full catalog index (IDs, names, categories, prices)\n'
            '   {"command": "INDEX", "params": {}, "reasoning": "..."}\n\n'
            '2. SEARCH — find products by keyword\n'
            '   {"command": "SEARCH", "params": {"keyword": "gaming laptop"}, "reasoning": "..."}\n\n'
            '3. READ — read a product or chunk of the catalog\n'
            '   {"command": "READ", "params": {"product_id": "LP002"}, "reasoning": "..."}\n'
            '   {"command": "READ", "params": {"chunk_id": 3}, "reasoning": "..."}\n\n'
            '4. FILTER — filter by category / price / brand\n'
            '   {"command": "FILTER", "params": {"category": "Laptop", "max_price": 80000}, "reasoning": "..."}\n\n'
            '5. COMPARE — side-by-side product comparison\n'
            '   {"command": "COMPARE", "params": {"product_ids": ["LP005", "LP007"]}, "reasoning": "..."}\n\n'
            '6. ANSWER — final answer\n'
            '   {"command": "ANSWER", "params": {"answer": "..."}, "reasoning": "..."}\n\n'
            "Catalog: 50 products | Categories: Laptop, Smartphone, Headphone, Tablet, "
            "Smart TV, Camera, Gaming Console, Smartwatch | Chunks: 10 (chunk_id 0-9, 5 products each)"
        )

    def available_commands(self) -> list[str]:
        return ["INDEX", "SEARCH", "READ", "FILTER", "COMPARE", "ANSWER"]

    def execute_command(self, command: str, params: dict) -> CommandResult:
        cmd = command.upper()
        try:
            if cmd == "INDEX":
                output = _cat.get_catalog_index()

            elif cmd == "SEARCH":
                keyword = params.get("keyword", "")
                products = _cat.search_products(keyword)
                if not products:
                    output = f"No products found for '{keyword}'."
                else:
                    lines = [f"Found {len(products)} product(s) matching '{keyword}':"]
                    for p in products[:15]:
                        lines.append(
                            f"  [{p.product_id}] {p.name} ({p.category}) — ₹{p.price_inr:,} | {p.rating}★"
                        )
                    output = "\n".join(lines)

            elif cmd == "READ":
                product_id = params.get("product_id")
                chunk_id = params.get("chunk_id")
                if product_id:
                    p = _cat.get_product_by_id(str(product_id).upper())
                    output = p.to_text() if p else f"Product '{product_id}' not found."
                elif chunk_id is not None:
                    output = _cat.get_chunk_text(int(chunk_id))
                else:
                    output = "READ requires 'product_id' or 'chunk_id'."

            elif cmd == "FILTER":
                max_p = params.get("max_price")
                min_p = params.get("min_price")
                if max_p is not None:
                    try:
                        max_p = int(str(max_p).replace(",", "").replace("₹", ""))
                    except ValueError:
                        max_p = None
                if min_p is not None:
                    try:
                        min_p = int(str(min_p).replace(",", "").replace("₹", ""))
                    except ValueError:
                        min_p = None
                products = _cat.filter_products(
                    category=params.get("category"),
                    max_price=max_p,
                    min_price=min_p,
                    brand=params.get("brand"),
                    keyword=params.get("keyword"),
                )
                if not products:
                    output = "No products matched the filter."
                else:
                    lines = [f"Filtered results ({len(products)} products):"]
                    for p in products:
                        lines.append(
                            f"  [{p.product_id}] {p.name} ({p.category}) — ₹{p.price_inr:,} | {p.rating}★"
                        )
                    output = "\n".join(lines)

            elif cmd == "COMPARE":
                ids = params.get("product_ids", [])
                products = [_cat.get_product_by_id(pid.upper()) for pid in ids]
                products = [p for p in products if p]
                if not products:
                    output = f"None of the specified products found: {ids}"
                else:
                    output = "COMPARISON:\n\n" + "\n\n---\n\n".join(p.to_text() for p in products)

            elif cmd == "ANSWER":
                output = params.get("answer", "")

            else:
                return CommandResult(
                    False, f"Unknown command '{command}'. Use: {', '.join(self.available_commands())}", command, params
                )

            return CommandResult(True, output, command, params)

        except Exception as e:
            return CommandResult(False, f"[ERROR executing {command}] {e}", command, params)

    def summary_stats(self) -> dict:
        from src.data.catalog import PRODUCTS
        cats: dict = {}
        for p in PRODUCTS:
            cats[p.category] = cats.get(p.category, 0) + 1
        return {"total_products": len(PRODUCTS), "categories": cats}
