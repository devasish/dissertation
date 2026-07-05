# System Architecture

## Overview

Three systems are implemented and compared:

| System | Description | Token Strategy |
|---|---|---|
| **Baseline** | Vanilla LLM — full catalog in one prompt | ~18,500 tokens/query |
| **RLM** | Iterative REPL-based reading | ~6,000 tokens/query |
| **Harness-RLM** | RLM + loop detection + caching | ~4,900 tokens/query |

## Component Map

```
src/
├── config.py                    ← Central configuration
├── data/
│   ├── catalog.py               ← 50-product synthetic catalog
│   └── benchmark.py             ← 20 QA pairs with ground truth
├── baseline/
│   └── vanilla_llm.py           ← System 1: naive context stuffing
├── rlm/
│   ├── repl.py                  ← REPL execution environment
│   └── processor.py             ← System 2: RLM inference loop
├── harness/
│   ├── loop_detector.py         ← Jaccard-based loop detection
│   ├── cache.py                 ← LRU result cache
│   └── controller.py            ← System 3: Harness-RLM
└── evaluation/
    ├── metrics.py               ← Summary and comparison metrics
    └── runner.py                ← Full benchmark runner
```

## REPL Commands

The RLM communicates with the catalog via structured JSON commands:

| Command | Parameters | Purpose |
|---|---|---|
| `INDEX` | none | View the catalog index |
| `SEARCH` | `keyword` | Find products by keyword |
| `READ` | `product_id` or `chunk_id` | Read a product or chunk |
| `FILTER` | `category`, `max_price`, `min_price`, `brand`, `keyword` | Filter products |
| `COMPARE` | `product_ids: [...]` | Side-by-side comparison of products |
| `ANSWER` | `answer` | Return the final answer |

## Harness Control Flow

```
Query arrives
     │
     ▼
[Harness checks token budget and step count]
     │
     ▼
[LLM generates a command]
     │
     ├─► Loop Detector: is this command similar to a previous one?
     │       YES → block, feed cached result or force ANSWER
     │       NO  → continue
     │
     ├─► Cache: has this command been executed before?
     │       YES → return cached output (saves tokens + latency)
     │       NO  → execute via REPL
     │
     ▼
[REPL executes command, result stored in cache]
     │
     ▼
[Result fed back to LLM]
     │
[Repeat until ANSWER or budget exhausted]
```

## Data Flow

```
catalog.py ──► REPLEnvironment ──► HarnessController ──► Gemini API
                                                          │
                                                   ┌──────▼──────┐
                                                   │ LoopDetector│
                                                   │ ResultCache │
                                                   │ ExecControl │
                                                   └──────┬──────┘
                                                          │
                                                    Final Answer
```
