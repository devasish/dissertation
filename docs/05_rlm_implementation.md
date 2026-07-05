# RLM Implementation

## Reference Paper

Zhang, A., Kraska, T., Khattab, O. (2025).
*Recursive Language Models*.
arXiv:2512.24601, MIT CSAIL.

## Core Idea

Standard LLMs process the entire input context at once.
RLMs treat the input as an *external environment* the model can explore programmatically.

```
Traditional LLM:
  prompt = [system + FULL_CATALOG + query]  →  answer

RLM:
  Step 1: [system + query] → SEARCH: "gaming laptop"
  Step 2: [system + query + search_results] → READ: LP002
  Step 3: [system + query + product_details] → ANSWER: "..."
```

The model reads only what it needs, not the entire catalog.

## Implementation

File: `src/rlm/processor.py`

### Command Protocol

The model outputs a JSON object per turn:

```json
{
  "command": "FILTER",
  "params": {"category": "Laptop", "max_price": 80000},
  "reasoning": "I need to find laptops under ₹80,000 first"
}
```

### REPL Environment

File: `src/rlm/repl.py`

Provides the following operations:
- `SEARCH keyword` → finds matching products across all fields
- `READ product_id` → returns full product details
- `READ chunk_id` → returns a 5-product chunk
- `FILTER category/price/brand` → filtered product list
- `COMPARE [ids]` → side-by-side comparison
- `ANSWER` → terminates the loop

### Termination Conditions

The RLM loop ends when:
1. Model issues `ANSWER` command
2. `max_steps` is reached (default: 10)
3. JSON parsing fails repeatedly

## Limitations (addressed by Harness)

| Limitation | Harness Solution |
|---|---|
| Model may re-issue same command | Loop Detector blocks repeated commands |
| Same product read multiple times | Result Cache returns cached output |
| No budget awareness | Execution Controller enforces step/token limits |
| Runs until max_steps regardless | Strategy Guidance nudges early ANSWER |
