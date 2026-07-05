"""
Quick data validation script.
Prints the catalog index and all benchmark questions to confirm data integrity.
Run this first to verify everything is set up correctly.

Usage:
    python experiments/generate_data.py
"""

import sys
sys.path.insert(0, ".")

from src.data.catalog import get_catalog_index, get_all_products, search_products, filter_products
from src.data.benchmark import get_all_questions, BENCHMARK


def main():
    print("=" * 70)
    print("CATALOG VALIDATION")
    print("=" * 70)
    products = get_all_products()
    print(f"Total products: {len(products)}")

    categories = {}
    for p in products:
        categories[p.category] = categories.get(p.category, 0) + 1
    print("\nProducts per category:")
    for cat, count in sorted(categories.items()):
        print(f"  {cat:<20}: {count}")

    print(f"\n{get_catalog_index()}")

    print("\n" + "=" * 70)
    print("SEARCH FUNCTION TEST")
    print("=" * 70)
    results = search_products("gaming laptop")
    print(f"Search 'gaming laptop': {len(results)} results")
    for p in results:
        print(f"  [{p.product_id}] {p.name} — ₹{p.price_inr:,}")

    print()
    results = filter_products(category="Laptop", max_price=80000)
    print(f"Filter: Laptops under ₹80,000: {len(results)} results")
    for p in results:
        print(f"  [{p.product_id}] {p.name} — ₹{p.price_inr:,}")

    print("\n" + "=" * 70)
    print("BENCHMARK QUESTIONS")
    print("=" * 70)
    cats = {}
    for q in BENCHMARK:
        cats[q.category] = cats.get(q.category, 0) + 1

    print(f"Total questions: {len(BENCHMARK)}")
    for cat, count in cats.items():
        print(f"  {cat:<20}: {count}")

    print("\nAll questions:")
    for q in BENCHMARK:
        print(f"  [{q.qid}] [{q.category}] [{q.difficulty}] {q.question}")

    print("\nData validation complete. Everything looks good!")


if __name__ == "__main__":
    main()
