"""
RLM Server — test client showing drop-in usage patterns.

Demonstrates that zero code changes are needed in the caller — only base_url changes.

Run the server first:
  cd dissertation/
  venv/bin/uvicorn server.rlm_server:app --host 0.0.0.0 --port 8080

Then run this script:
  venv/bin/python server/test_client.py
"""

from __future__ import annotations

import os
import sys
import time

RLM_BASE_URL = "http://localhost:8080"

# ── Test 1: openai SDK (drop-in) ─────────────────────────────────────────────

def test_openai_sdk():
    """Exact OpenAI SDK usage — only base_url changes."""
    try:
        from openai import OpenAI
    except ImportError:
        print("[SKIP] openai SDK not installed (pip install openai)")
        return

    # ← This is the ONLY line that differs from a regular OpenAI call
    client = OpenAI(base_url=RLM_BASE_URL, api_key="not-needed")

    doc = """
    Product Catalog Extract:
    - iPhone 15 Pro: ₹134,900 | A17 Pro chip, titanium frame, 48MP camera
    - Samsung Galaxy S24 Ultra: ₹129,999 | Snapdragon 8 Gen 3, S-Pen, 200MP camera
    - Google Pixel 8 Pro: ₹106,999 | Tensor G3 chip, best-in-class camera AI
    - OnePlus 12: ₹64,999 | Snapdragon 8 Gen 3, 100W charging, Hasselblad camera
    """.strip()

    print("\n=== Test 1: OpenAI SDK (drop-in) ===")
    print(f"base_url = {RLM_BASE_URL!r}  ← only change")

    t0 = time.perf_counter()
    response = client.chat.completions.create(
        model="rlm",
        messages=[
            {"role": "system", "content": doc},
            {"role": "user",   "content": "Which phone has the best camera under ₹1,10,000?"},
        ],
    )
    elapsed = time.perf_counter() - t0

    print(f"Answer:  {response.choices[0].message.content}")
    print(f"Tokens:  {response.usage.total_tokens}")
    print(f"Latency: {elapsed:.1f}s")


# ── Test 2: raw requests (curl equivalent) ───────────────────────────────────

def test_raw_requests():
    """Plain HTTP — shows any HTTP client works."""
    try:
        import requests
    except ImportError:
        print("[SKIP] requests not installed (pip install requests)")
        return

    doc = """
    Quarterly Sales Report — Q3 2025
    - Electronics:  ₹24.5 Cr  (+18% YoY)
    - Apparel:      ₹12.1 Cr  (-3% YoY)
    - Furniture:    ₹8.7 Cr   (+7% YoY)
    - Groceries:    ₹31.2 Cr  (+22% YoY)
    - Total:        ₹76.5 Cr  (+14% YoY)

    Top performers: iPhones, Organic grocery kits, Work-from-home furniture.
    Underperformers: Fast fashion, Budget earphones.
    """.strip()

    print("\n=== Test 2: Raw HTTP (requests) ===")

    t0 = time.perf_counter()
    resp = requests.post(
        f"{RLM_BASE_URL}/v1/chat/completions",
        json={
            "model": "rlm",
            "messages": [
                {"role": "system", "content": doc},
                {"role": "user",   "content": "What drove growth this quarter and what declined?"},
            ],
            "rlm_max_iterations": 5,
        },
        timeout=120,
    )
    elapsed = time.perf_counter() - t0

    data = resp.json()
    print(f"Status:  {resp.status_code}")
    print(f"Answer:  {data['choices'][0]['message']['content']}")
    print(f"Tokens:  {data['usage']['total_tokens']}")
    print(f"Latency: {elapsed:.1f}s")
    meta = data.get("rlm_metadata", {})
    if meta.get("iterations"):
        print(f"Iters:   {[f\"#{i['iter']}:{i['duration_s']}s\" for i in meta['iterations']]}")


# ── Test 3: streaming ────────────────────────────────────────────────────────

def test_streaming():
    """Streaming response — see RLM iterations as they happen."""
    try:
        import requests
    except ImportError:
        print("[SKIP] requests not installed")
        return

    doc = """
    Flipkart Engineering Wiki — Microservices Architecture

    Service: order-service
      - Owns: order creation, payment initiation, order status
      - DB: MySQL (orders, order_items tables)
      - Upstream: product-service (inventory check), payment-gateway
      - SLA: p99 < 200ms

    Service: inventory-service
      - Owns: stock levels, warehouse routing, reservation
      - DB: Redis (hot path) + Cassandra (cold storage)
      - Upstream: warehouse-service
      - SLA: p99 < 50ms

    Service: notification-service
      - Owns: email, SMS, push notifications
      - Event-driven: consumes from Kafka topic `order.events`
      - No DB (stateless)
    """.strip()

    print("\n=== Test 3: Streaming ===")
    print("Watching RLM iterations stream in real time:\n")

    with requests.post(
        f"{RLM_BASE_URL}/v1/chat/completions",
        json={
            "model": "rlm",
            "stream": True,
            "messages": [
                {"role": "system", "content": doc},
                {"role": "user",   "content": "Which service owns inventory and what is its SLA?"},
            ],
            "rlm_max_iterations": 5,
        },
        stream=True,
        timeout=120,
    ) as resp:
        for line in resp.iter_lines():
            if not line:
                continue
            line = line.decode()
            if line.startswith(":"):
                continue  # SSE comment / ping
            if line == "data: [DONE]":
                print("\n[stream complete]")
                break
            if line.startswith("data: "):
                import json
                chunk = json.loads(line[6:])
                content = chunk["choices"][0]["delta"].get("content", "")
                if content:
                    print(content, end="", flush=True)


# ── Test 4: LangChain (if installed) ─────────────────────────────────────────

def test_langchain():
    """LangChain ChatOpenAI — zero code changes."""
    try:
        from langchain_openai import ChatOpenAI
        from langchain_core.messages import HumanMessage, SystemMessage
    except ImportError:
        print("[SKIP] langchain-openai not installed (pip install langchain-openai)")
        return

    print("\n=== Test 4: LangChain ChatOpenAI (drop-in) ===")

    # ← Only change: base_url points to RLM server
    llm = ChatOpenAI(
        base_url=RLM_BASE_URL,
        api_key="not-needed",
        model="rlm",
    )

    doc = "Company handbook: PTO policy is 20 days/year. Remote work allowed 3 days/week. Expenses reimbursed within 30 days."

    response = llm.invoke([
        SystemMessage(content=doc),
        HumanMessage(content="How many PTO days do we get and how quickly are expenses reimbursed?"),
    ])
    print(f"Answer: {response.content}")


# ── Main ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print(f"Testing RLM Server at {RLM_BASE_URL}")
    print("=" * 60)

    # Health check first
    try:
        import requests
        r = requests.get(f"{RLM_BASE_URL}/health", timeout=5)
        print(f"Health: {r.json()}")
    except Exception as e:
        print(f"[ERROR] Server not reachable: {e}")
        print(f"Start it with: venv/bin/uvicorn server.rlm_server:app --port 8080")
        sys.exit(1)

    # Run selected tests
    tests = sys.argv[1:] or ["1", "2"]  # default: tests 1 and 2
    for t in tests:
        if t == "1":   test_openai_sdk()
        elif t == "2": test_raw_requests()
        elif t == "3": test_streaming()
        elif t == "4": test_langchain()
        else:          print(f"Unknown test: {t}")
