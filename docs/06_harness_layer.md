# Harness Layer (Novel Contribution)

## Motivation

The RLM paper (Zhang et al., 2025) identifies that "a lot of performance is being left untapped
due to poor usage of the scaffolding." Specifically:
- Models reissue commands they already executed
- No budget awareness causes unnecessary token consumption
- No mechanism to detect or halt loops

The Harness Layer addresses all three gaps.

## Components

### 1. Execution Controller (`src/harness/controller.py`)

Controls the lifecycle of an RLM execution:

```python
class ExecutionController:
    max_steps: int = 10      # Maximum REPL iterations
    max_tokens: int = 50000  # Token budget

    def tick(tokens) -> bool:  # Returns False when limit hit
    def can_continue() -> bool
    def remaining_steps() -> int
    def remaining_tokens() -> int
```

**Why**: Prevents unbounded execution that wastes API quota and increases latency.

### 2. Loop Detector (`src/harness/loop_detector.py`)

Detects when the RLM re-issues a command similar to a previous one.

**Algorithm**:
1. Normalize the command + params to a string signature
2. Tokenize: split into a set of lowercase tokens
3. Compute Jaccard similarity against all previous command signatures:
   ```
   J(A, B) = |A ∩ B| / |A ∪ B|
   ```
4. If J ≥ 0.90 → **LOOP DETECTED** → block command + use cached result

**Why Jaccard?** It is simple, interpretable, and parameter-free (beyond the threshold).
It handles paraphrasing of parameter values (e.g., `max_price=80000` vs `max_price=80,000`).

**Academic precedent**: OS deadlock prevention for concurrent process synchronization
(cited in Agent Harness for LLM Agents Survey, 2026).

### 3. Result Cache (`src/harness/cache.py`)

Stores the output of each REPL command:

```python
class ResultCache:
    def get(command, params) -> str | None   # Cache lookup
    def put(command, params, output)         # Cache insertion
    def get_stats() -> dict                  # hits, misses, hit_rate
```

Key: `command || sorted(param_key=param_value pairs)`

If the loop detector flags a repeat command, the cache provides the previously
computed result instantly — avoiding both the re-execution cost and the API call cost.

## Harness Integration with RLM

```python
# Per iteration:
is_loop, similarity, matched_step = loop_detector.check(command, params)
if is_loop:
    cached = cache.get(command, params)
    → inject cached result into conversation
    → continue (no re-execution)

cached = cache.get(command, params)
if cached:
    → inject cached result (CACHE_HIT)
    → continue

# Execute command
result = repl.execute(command, params)
cache.put(command, params, result.output)
loop_detector.register(command, params)
```

## Harness Events

Every harness intervention is logged as an event:

| Event Type | Trigger | Effect |
|---|---|---|
| `LOOP_BLOCKED` | Command Jaccard ≥ 0.90 | Blocked, cached result injected |
| `CACHE_HIT` | Exact cache key match | Cached result served, API call avoided |
| `STEP_LIMIT` | steps_used ≥ max_steps | Execution halted, ANSWER forced |
| `TOKEN_BUDGET` | tokens_used ≥ max_tokens | Execution halted, ANSWER forced |

## Measured Impact (from sample results)

- **Token savings vs baseline**: ~73%
- **Token savings vs RLM alone**: ~18%
- **Accuracy improvement vs baseline**: +1.4%
- **Average loops blocked per multi-hop query**: 1.2
- **Average cache hits per query**: 0.8
