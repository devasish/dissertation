# Context-Aware Harness Framework (CAHF) for Recursive Language Models
## Measuring and Mitigating Context Rot in Long-Context AI Agents

**Student:** Devasish Ghosh | BITS ID: 2024AA05609
**Degree:** MTech in AI & ML — BITS Pilani (WILP)
**Course:** AIMLCZG628T — Dissertation
**Organisation:** Flipkart Internet Pvt Ltd, Bengaluru
**Supervisor:** Saovik Singh (Director - Engineering, Flipkart)

---

## Quick Start (5 minutes)

```bash
# 1. Clone / navigate to the project directory
cd dissertation/

# 2. One-command setup
bash setup.sh

# 3. Add your Gemini API key
echo "GEMINI_API_KEY=your_key_here" > .env

# 4. Validate data (no API key needed)
source venv/bin/activate
python experiments/generate_data.py

# 5. Run a quick 4-question test on ecommerce domain
python experiments/run_experiments.py --quick

# 6. Run OSS codebase benchmark (Celery v5.4.0)
python -m src.evaluation.runner --usecase usecases/oss_codebase.yaml

# 7. Launch the Streamlit demo
streamlit run app/demo.py
```

The demo opens at http://localhost:8501

---

## Project Overview

### The Problem: Context Rot

Large Language Models degrade measurably as input context grows — a phenomenon called
**Context Rot**. Chroma (2025) tested 18 frontier LLMs and found every single one shows
monotonically decreasing performance beyond 100,000 tokens. Su et al. (2021) showed this
is a structural consequence of Rotary Positional Embeddings (RoPE) — not a configuration
issue that can be tuned away.

In Flipkart's production systems, this causes:
- Higher API costs as product descriptions fill the context window
- Inconsistent AI shopping assistant responses
- Degraded developer-agent accuracy over large codebases

### The Solution: CRI + CAHF

This dissertation makes **two original contributions**:

1. **Context Rot Index (CRI)** — the first composite metric that directly quantifies context
   rot during LLM query execution, combining information loss, execution waste, and context
   bloat into a single score in [0, 1].

2. **Context-Aware Harness Framework (CAHF)** — a 6-module framework that wraps the RLM
   inference loop with self-monitoring and adaptive execution governance, driven by the CRI.

### Three-System Comparative Evaluation

| System | Approach | Avg Tokens (ecommerce) | Accuracy | CRI |
|--------|----------|------------------------|----------|-----|
| **System 1 — Baseline** | Full context in one prompt | 18,474 | 0.975 | high |
| **System 2 — RLM** | Iterative REPL loop (Zhang et al., 2025) | 5,981 | 0.975 | moderate |
| **System 3 — CAHF-RLM** | RLM + CRI-driven governance **(this work)** | **4,904** | **0.989** | **low** |

**Key result: CAHF-RLM achieves 73% token savings with improved accuracy and the lowest CRI.**

Celery OSS codebase benchmark (28 questions) — full run in progress; see `results/`.

---

## Academic Contribution

### Contribution 1 — Context Rot Index (CRI)

A novel composite metric for quantifying context rot, computed for all three systems to
enable objective comparison.

```
CRI = α·ΔAccuracy + β·LoopRatio + γ·RedundancyRatio   ∈ [0, 1]

    ΔAccuracy       = 1 − keyword_accuracy_score   (information loss)
    LoopRatio       = detected_loops / max_steps   (execution waste)
    RedundancyRatio = cache_hits / total_commands  (context bloat)

    α = 0.50  β = 0.30  γ = 0.20   (constraint: α + β + γ = 1.0)
```

Interpretation thresholds:

| CRI Range | Interpretation | Action |
|-----------|---------------|--------|
| < 0.30 | Low rot — healthy | CONTINUE |
| 0.30 – 0.59 | Moderate rot — monitor | BROADEN / REFRESH |
| ≥ 0.60 | High rot — intervene | FORCE_CONCLUDE |

During query execution, a **running CRI** is computed at each step (accuracy term excluded,
β and γ renormalized) to enable real-time adaptation by the Adaptive Planner.

### Contribution 2 — CAHF Architecture (6 Modules)

| Module | Role | Novelty |
|--------|------|---------|
| **Context Analyzer** | Computes running CRI per step | Novel — first rot meter |
| **Adaptive Planner** | Issues advisories based on CRI | Novel — adaptive governance |
| **Loop Detector** | Blocks near-duplicate commands (Jaccard ≥ 0.90) | Novel |
| **Memory Manager** | LRU cache memoises REPL outputs (50 entries) | Novel application |
| **Execution Controller** | Enforces step limits + 50K token budget | Novel application |
| **Output Evaluator** | Computes post-hoc full CRI from final accuracy | Novel |

#### Adaptive Planner Advisories

The planner reads running CRI, steps remaining, loop ratio, and redundancy ratio at each
step and emits one of four advisories:

| Advisory | Trigger Condition | Action |
|----------|------------------|--------|
| `CONTINUE` | Healthy CRI | No intervention |
| `BROADEN` | loop_ratio ≥ 0.40 | Inject hint to try a different command type |
| `FORCE_CONCLUDE` | steps ≤ 2 **and** running CRI ≥ 0.55 | Force immediate ANSWER |
| `REFRESH` | redundancy_ratio ≥ 0.50 | Bypass cache once to break stale patterns |

---

## Project Structure

```
dissertation/
├── README.md                         ← This file
├── requirements.txt                  ← pip dependencies
├── .env.example                      ← Environment template
├── setup.sh                          ← One-command setup
│
├── src/
│   ├── config.py                     ← Central configuration (all tuneable params)
│   │
│   ├── core/                         ← Pluggable interfaces (ABCs)
│   │   ├── datasource.py             ← DataSource ABC (execute_command, get_full_context)
│   │   └── llm_backend.py            ← LLMBackend ABC (generate, count_tokens, build_contents)
│   │
│   ├── datasources/                  ← Concrete DataSource implementations
│   │   ├── catalog_source.py         ← Ecommerce product catalog (50 products)
│   │   ├── codebase_source.py        ← OSS codebase (reads Python files on-demand)
│   │   └── confluence_source.py      ← Confluence documentation pages
│   │
│   ├── llm_backends/                 ← Concrete LLMBackend implementations
│   │   ├── gemini_backend.py         ← Google Gemini (default)
│   │   └── openai_backend.py         ← OpenAI-compatible endpoint
│   │
│   ├── baseline/
│   │   └── vanilla_llm.py            ← System 1: full-context single-prompt baseline
│   │
│   ├── rlm/
│   │   ├── repl.py                   ← REPL command executor (LIST, READ, SEARCH, ANSWER)
│   │   ├── processor.py              ← System 2: custom RLM inference loop
│   │   └── official_processor.py     ← System 2 (alt): official rlms library adapter
│   │
│   ├── harness/                      ← CAHF modules (primary dissertation contribution)
│   │   ├── context_analyzer.py       ← CRI computation (running + post-hoc)
│   │   ├── adaptive_planner.py       ← Advisory system (CONTINUE/BROADEN/FORCE_CONCLUDE/REFRESH)
│   │   ├── loop_detector.py          ← Jaccard-based loop detection
│   │   ├── cache.py                  ← LRU result cache
│   │   └── controller.py             ← System 3: full CAHF-RLM orchestration
│   │
│   ├── evaluation/
│   │   ├── metrics.py                ← Summary statistics
│   │   └── runner.py                 ← Benchmark runner (all 3 systems, CRI output)
│   │
│   ├── data/
│   │   ├── catalog.py                ← Synthetic Flipkart-inspired product catalog
│   │   └── benchmark.py              ← Ecommerce QA benchmark (20 questions)
│   │
│   └── usecases/
│       └── loader.py                 ← YAML usecase loader
│
├── usecases/                         ← Usecase configuration files (YAML)
│   ├── ecommerce.yaml                ← Flipkart catalog (20 questions)
│   ├── codebase.yaml                 ← Generic codebase Q&A
│   ├── confluence.yaml               ← Documentation Q&A
│   └── oss_codebase.yaml             ← Celery v5.4.0 (28 questions) — primary benchmark
│
├── data/
│   ├── benchmarks/
│   │   └── oss_codebase.json         ← 28 Celery benchmark questions (6 categories)
│   └── oss/
│       └── celery-src/               ← Celery v5.4.0 source (gitignored)
│
├── server/
│   ├── rlm_server.py                 ← OpenAI-compatible RLM server (FastAPI + SSE)
│   └── test_client.py                ← Server smoke-test client
│
├── experiments/
│   ├── generate_data.py              ← Validate catalog + benchmark (no API needed)
│   └── run_experiments.py            ← Run ecommerce benchmark subset/full
│
├── app/
│   └── demo.py                       ← Streamlit viva demo
│
└── results/
    └── sample_results.json           ← Pre-computed ecommerce benchmark results
```

---

## Benchmark Domains

### Domain 1 — Ecommerce Catalog (completed)
- 50-product Flipkart-inspired synthetic catalog
- 20 QA questions: simple lookup, filtering, comparison, multi-hop reasoning
- Full context: ~18K tokens (stresses baseline; RLM/CAHF retrieve chunks on demand)

### Domain 2 — Celery OSS Codebase (in progress)
- Celery v5.4.0: 158 Python files, 40,365 lines of source
- 28 questions across 6 categories:

| Category | Questions | Focus |
|----------|-----------|-------|
| Architecture | 5 | App class, worker, backends, beat, canvas |
| Execution Flow | 6 | apply_async path, retry, chord, revoke |
| Configuration | 5 | Serializers, Redis setup, concurrency pools, time limits |
| API & Interfaces | 5 | Task decorators, apply_async params, AsyncResult, inspect |
| Error Handling | 4 | Lifecycle callbacks, time limits, worker crash, chord errors |
| Cross-module | 3 | kombu integration, autodiscovery, signals |

- Simulates the **developer-agent use case**: engineers querying large internal codebases
- Full context at once: ~200K characters — well beyond effective attention range for System 1

---

## Running Experiments

```bash
# Ecommerce: full 20-question benchmark (~20 min)
python experiments/run_experiments.py

# Ecommerce: quick 4-question test (~5 min)
python experiments/run_experiments.py --quick

# Celery OSS: all 3 systems, 28 questions
python -m src.evaluation.runner --usecase usecases/oss_codebase.yaml

# Celery OSS: single question smoke-test (CC05)
python -m src.evaluation.runner --usecase usecases/oss_codebase.yaml --qids CC05
```

Results are saved to `results/benchmark_results_YYYYMMDD_HHMMSS.json`.

---

## Configuration

Edit `src/config.py` or `.env`:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `GEMINI_MODEL` | `gemini-2.5-flash` | Gemini model |
| `RLM_MAX_STEPS` | `10` | Max REPL iterations per query |
| `RLM_MAX_TOKENS` | `50_000` | Token budget per query (input + output) |
| `HARNESS_LOOP_SIMILARITY_THRESHOLD` | `0.90` | Jaccard threshold for loop detection |
| `HARNESS_CACHE_ENABLED` | `True` | Enable/disable LRU result cache |
| `HARNESS_STRATEGY_ENABLED` | `True` | Enable/disable Adaptive Planner |

CRI weights (in `src/harness/context_analyzer.py`):

| Weight | Default | Component |
|--------|---------|-----------|
| `alpha` | `0.50` | ΔAccuracy (information loss) |
| `beta` | `0.30` | LoopRatio (execution waste) |
| `gamma` | `0.20` | RedundancyRatio (context bloat) |

---

## Demo Guide (for Viva)

### Tab 1: Live Demo
- Enter any product query and click **Run All 3 Systems**
- Shows side-by-side: answers, token counts, latency, CRI, harness events

**Good demo queries:**
- "Which gaming laptops under ₹80,000 have a dedicated GPU?"
- "Compare Sony WH-1000XM5 and Sennheiser Momentum 4 for work from home"
- "Best smartphone for photography under ₹30,000"

### Tab 2: Benchmark Results
- Pre-loaded from `results/sample_results.json`
- Shows accuracy, tokens, CRI across all 20 questions

### Tab 3: Execution Trace
- See step-by-step commands the RLM issued
- Shows where CAHF intervened: 🔄 loop blocked, ⚡ cache hit, 📊 CRI advisory

### Tab 4: Architecture
- CAHF module diagram and CRI formula explanation

---

## Key References

1. **Zhang, A., Kraska, T., Khattab, O.** (2025). *Recursive Language Models*.
   arXiv:2512.24601. MIT CSAIL.

2. **Liu, N. F. et al.** (2024). *Lost in the Middle: How Language Models Use Long Contexts*.
   Transactions of the ACL.

3. **Su, J. et al.** (2021). *RoFormer: Enhanced Transformer with Rotary Position Embedding*.
   arXiv:2104.09864. [Formal basis for Context Rot]

4. **Yao, S. et al.** (2023). *ReAct: Synergizing Reasoning and Acting in Language Models*.
   ICLR 2023.

5. **Vaswani, A. et al.** (2017). *Attention Is All You Need*. NeurIPS 2017.

6. **Chroma Research** (2025). *Context Rot: Evaluating LLM Performance Degradation
   with Increasing Input Tokens*.

7. **Xu, J. et al.** (2026). *Agent Harness for Large Language Model Agents: A Survey*.
   Preprints.org.

8. **Lewis, P. et al.** (2020). *Retrieval-Augmented Generation for Knowledge-Intensive
   NLP Tasks*. NeurIPS 2020.

---

## Contact

**Devasish Ghosh**
BITS Pilani WILP | MTech AI & ML
Flipkart Internet Pvt Ltd, Bengaluru
Email: devasish.ghosh@flipkart.com
