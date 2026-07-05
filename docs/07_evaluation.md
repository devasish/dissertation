# Evaluation Framework

## Benchmark

20 questions over a 50-product synthetic e-commerce catalog (Flipkart-inspired).

### Question Categories

| Category | Count | Description |
|---|---|---|
| `simple_lookup` | 5 | Direct attribute lookup (price, RAM, battery) |
| `filtering` | 5 | Find all products matching criteria |
| `comparison` | 5 | Compare two products head-to-head |
| `multi_hop` | 5 | Multi-step reasoning (filter → compare → recommend) |

### Scoring

**Keyword-based accuracy** (interpretable, no LLM judge needed for demo):
```
score = matched_key_terms / total_key_terms
```
Each question has 2–4 key terms that must appear in the answer.
Score ∈ [0.0, 1.0].

### Example

```
Q06: "List all gaming laptops under ₹80,000 with a dedicated GPU."
Key terms: ["Lenovo IdeaPad Gaming", "MSI Thin GF63", "Acer Nitro 5"]
Answer mentions all three → score = 1.0
Answer mentions only one → score = 0.33
```

## Metrics Collected

| Metric | Unit | Description |
|---|---|---|
| `accuracy` | 0.0–1.0 | Keyword match ratio |
| `total_tokens` | count | Input + output tokens consumed |
| `latency_s` | seconds | Wall-clock time per query |
| `steps` | count | Number of REPL iterations |
| `loop_events` | count | Harness loop blocks |
| `cache_stats.hits` | count | Cache hits per query |

## Results Summary (from sample_results.json)

| Metric | Baseline | RLM | Harness-RLM |
|---|---|---|---|
| Accuracy (mean) | 0.975 | 0.975 | **0.989** |
| Tokens (mean) | 18,474 | 5,981 | **4,904** |
| Latency (mean, s) | **3.25** | 12.65 | 10.37 |
| Steps (mean) | **1.0** | 4.95 | 4.05 |

**Key findings:**
1. Harness-RLM achieves **73.4% token savings** vs baseline with equal or better accuracy
2. Harness-RLM achieves **18% additional token savings** over uncontrolled RLM
3. Accuracy improves marginally (+1.4%) due to harness preventing redundant reads
4. Multi-hop questions show the clearest loop-blocking benefit (avg 1.2 blocks/query)
5. Latency is higher for RLM/Harness than baseline due to multi-step API calls

## Interpreting Latency

The baseline is faster in wall-clock time because it uses a single API call.
However, the token cost comparison is more commercially relevant —
API pricing is per token, not per call. At scale:

- 1M queries/day × 18,474 tokens = **18.5B tokens/day** (baseline)
- 1M queries/day × 4,904 tokens = **4.9B tokens/day** (Harness-RLM)
- Savings: **~73% reduction in API cost**

This directly addresses Flipkart's production concern about scaling AI agent costs.
