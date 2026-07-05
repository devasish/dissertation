# Recursive Language Models (RLM) to Mitigate Context Rot in AI Agents: A Harness-Based Approach

**BITS ZG628T: Dissertation**

by

**Devasish Ghosh**
**2024AA05609**

Dissertation work carried out at

**Flipkart Internet Pvt Ltd., Bengaluru, Karnataka, India**

Submitted in partial fulfilment of **MTech in Artificial Intelligence & Machine Learning** degree programme

Under the Supervision of

**Saovik Singh**
**Flipkart Internet Pvt Ltd., Bengaluru, Karnataka, India**

**BIRLA INSTITUTE OF TECHNOLOGY & SCIENCE**
**PILANI (RAJASTHAN)**

**June, 2026**

---

## ABSTRACT

Large Language Models (LLMs) are increasingly deployed in agentic AI systems that process long and complex inputs. However, these systems suffer from a critical limitation known as **Context Rot** — the degradation in model accuracy, coherence, and reasoning quality as the input context grows beyond the model's effective attention span. This phenomenon stems from the decay of positional attention weights (RoPE decay) over distant tokens, resulting in the model progressively losing information from earlier parts of the context.

This dissertation investigates **Recursive Language Models (RLMs)** as a principled solution to context rot. An RLM, as proposed by Zhang et al. (arXiv:2512.24601, MIT CSAIL, 2025), replaces the single-shot context-stuffing pattern with an iterative Read-Eval-Print Loop (REPL) mechanism: instead of consuming the entire context at once, the model issues structured commands to selectively retrieve and process relevant portions of the data across multiple iterations.

While RLMs address context rot effectively, they introduce new risks: unbounded recursion, redundant command loops, and unnecessary token expenditure. To address these shortcomings, this dissertation proposes a novel **Harness Layer** — an execution control and orchestration framework wrapping the RLM loop. The harness consists of three core components: an **ExecutionController** that enforces hard step and token budget limits, a **LoopDetector** that identifies and breaks repetitive command patterns using Jaccard similarity, and a **ResultCache** that memoises REPL outputs via an LRU cache to eliminate redundant retrievals.

The system is evaluated across three use cases — ecommerce product catalog Q&A, codebase repository exploration, and Confluence documentation retrieval — using a unified benchmarking framework. Three systems are compared: (1) Vanilla LLM Baseline, (2) RLM using the official `rlms` library, and (3) Harness-guided RLM. Early results indicate that the Harness-RLM system reduces token consumption significantly while maintaining or improving answer accuracy over the baseline.

Additionally, an **OpenAI-compatible RLM Server** is implemented, enabling drop-in replacement of any LLM endpoint with an RLM-backed service without any changes to the calling application code — a practical contribution for benchmarking RLM in production-adjacent settings.

**Supervisor's Signature:**

**Name:** Saovik Singh

**Date:**

**Place:** Bengaluru, Karnataka, India

---

**Student's Signature:**

**Name:** Devasish Ghosh

**Date:**

**Place:** Bengaluru, Karnataka, India

---

## CONTENTS

| Section | Title | Page |
|---|---|---|
| 1 | System Architecture Overview | — |
| 2 | Module Descriptions | — |
| 2.1 | DataSource Abstraction Layer | — |
| 2.2 | LLM Backend Abstraction Layer | — |
| 2.3 | System 1 — Vanilla LLM Baseline | — |
| 2.4 | System 2 — RLM Processor (Official Library) | — |
| 2.5 | System 3 — Harness-Controlled RLM | — |
| 2.6 | REPL Environment | — |
| 2.7 | Benchmark and Evaluation Framework | — |
| 2.8 | RLM Server — OpenAI-Compatible API | — |
| 2.9 | Streamlit Demo Application | — |
| 3 | Functional Description of the Three-System Architecture | — |
| 4 | Key Technical Specifications | — |
| 5 | Design Considerations | — |
| 6 | Progress and Future Plan | — |
| 7 | Abbreviations | — |

---

## 1. SYSTEM ARCHITECTURE OVERVIEW

The dissertation implements a three-system comparative architecture to study and quantify the effects of context rot and evaluate the effectiveness of RLM-based mitigation strategies.

**Figure 1: High-Level System Architecture**

```
┌─────────────────────────────────────────────────────────────────────┐
│                         USER QUERY                                   │
└─────────────────────────┬───────────────────────────────────────────┘
                          │
          ┌───────────────┼────────────────────┐
          ▼               ▼                    ▼
  ┌──────────────┐ ┌─────────────────┐ ┌──────────────────────┐
  │  SYSTEM 1    │ │   SYSTEM 2      │ │      SYSTEM 3        │
  │ Vanilla LLM  │ │   RLM           │ │  Harness-RLM         │
  │  Baseline    │ │(official rlms   │ │ (Custom RLM loop +   │
  │              │ │   library)      │ │  Harness Layer)      │
  └──────┬───────┘ └────────┬────────┘ └──────────┬───────────┘
         │                  │                      │
         │          REPL loop + tools      Harness guards:
         │          (Python code blocks)   ExecutionController
         │          execute_command()      LoopDetector
         │          list_commands()        ResultCache
         │                  │                      │
         └──────────────────┼──────────────────────┘
                            │
              ┌─────────────▼─────────────┐
              │    DataSource Interface   │
              │  ┌─────────────────────┐  │
              │  │   CatalogSource     │  │
              │  │   CodebaseSource    │  │
              │  │   ConfluenceSource  │  │
              │  └─────────────────────┘  │
              └───────────────────────────┘
                            │
              ┌─────────────▼─────────────┐
              │   LLM Backend Interface   │
              │  ┌─────────────────────┐  │
              │  │   GeminiBackend     │  │
              │  │   OpenAIBackend     │  │
              │  └─────────────────────┘  │
              └───────────────────────────┘
```

The architecture is designed around two key abstractions — `DataSource` and `LLMBackend` — which decouple the three inference systems from any specific domain or model provider. All three systems can be benchmarked across any use case by simply configuring the appropriate data source, without changes to the inference logic.

---

## 2. MODULE DESCRIPTIONS

The system consists of the following major modules:

### 2.1 DataSource Abstraction Layer

The `DataSource` abstract base class defines a uniform interface for all data domains. Any domain that implements this interface can be used interchangeably across all three systems without modification.

**Key interface methods:**

| Method | Description |
|---|---|
| `get_full_context()` | Returns the complete data as a single string (used by Baseline) |
| `get_commands_prompt()` | Returns documentation of available commands (used by RLM loop) |
| `execute_command(command, params)` | Executes a named command and returns a `CommandResult` |
| `available_commands()` | Lists all supported command names |
| `summary_stats()` | Returns metadata statistics about the data source |

**Three concrete implementations are provided:**

**(a) CatalogSource:** Wraps the Flipkart synthetic ecommerce product catalog (50 products across 8 categories). Supports commands: `INDEX`, `SEARCH`, `READ`, `FILTER`, `COMPARE`, `ANSWER`. Used as the primary use case for benchmarking.

**(b) CodebaseSource:** Walks one or more repository directory trees, builds a file index, and supports `INDEX`, `SEARCH`, `READ` (with optional line ranges), `FILTER` (by extension or directory), and `GREP` (regex search). Configurable via `include_extensions` and `exclude_dirs` parameters.

**(c) ConfluenceSource:** Accepts documentation pages as Markdown file paths or inline title/content dictionaries. Supports `INDEX`, `SEARCH`, `READ` (by page ID or title), and `FILTER` (by tag or title keyword).

---

### 2.2 LLM Backend Abstraction Layer

The `LLMBackend` abstract base class decouples the inference systems from any specific LLM provider. This enables future integration of additional models without modifying the core RLM logic.

**Key interface methods:**

| Method | Description |
|---|---|
| `generate(contents, temperature, max_output_tokens)` | Performs a single LLM generation |
| `count_tokens(contents)` | Counts tokens for a given content object |
| `build_contents(conversation)` | Converts a conversation list to the provider's native format |
| `model_id` | Property returning the active model identifier |

**Two concrete implementations are provided:**

**(a) GeminiBackend:** Uses the `google.genai` SDK (new Google Gen AI SDK). Wraps the shared `llm_client` module. Default model: `gemini-2.5-flash`.

**(b) OpenAIBackend:** Uses the `openai` Python SDK with `tiktoken` for token counting. Converts the internal conversation format to OpenAI's `{role, content}` message format.

---

### 2.3 System 1 — Vanilla LLM Baseline

The baseline system represents the conventional approach to long-context question answering: the entire data source context is retrieved via `DataSource.get_full_context()` and concatenated into a single prompt. The LLM is then queried once with this full context to produce an answer.

This system deliberately demonstrates **context rot** — as the context grows, early information is increasingly ignored by the model due to attention decay. The baseline serves as the reference point against which RLM and Harness-RLM improvements are measured.

**Processing flow:**
1. Load full context from DataSource in a single call
2. Construct a monolithic prompt: `[system_prompt + context + query]`
3. Single LLM call → answer
4. Record tokens, latency, and accuracy

**Implemented in:** `src/baseline/vanilla_llm.py`

---

### 2.4 System 2 — RLM Processor (Official Library)

System 2 uses the **official `rlms` library** (`pip install rlms`) authored by Alex Zhang, the lead author of the foundational RLM paper (arXiv:2512.24601). This ensures that the RLM comparison baseline faithfully represents the paper's intended implementation.

The official library provides an `RLM` class that operates through a Python REPL environment. The model writes Python code in `\`\`\`repl` blocks, the REPL executes the code, stdout is returned to the model, and the loop continues until the model sets `answer["ready"] = True`.

**Integration with DataSource:**

The DataSource is surfaced to the REPL as three Python-callable `custom_tools`:

| Tool | Signature | Purpose |
|---|---|---|
| `execute_command` | `(command: str, **params) → str` | Execute any DataSource command by name |
| `list_commands` | `() → str` | Return full command documentation |
| `get_summary` | `() → dict` | Return data source statistics |

The model receives the full data overview as the REPL `context` variable (via `DataSource.get_full_context()`) and the user query as `root_prompt`. It then writes iterative Python code to call `execute_command("SEARCH", query="...")`, `execute_command("READ", product_id="...")`, etc., building its answer across multiple REPL iterations.

**Processing flow:**
1. Build `custom_tools` dict from DataSource methods
2. Pass `get_full_context()` output as REPL context payload
3. Run `RLM.completion(prompt=context, root_prompt=query)`
4. RLM iterates internally using the Gemini 2.5 Flash backend
5. Final answer extracted from `result.response`

**Implemented in:** `src/rlm/official_processor.py`

---

### 2.5 System 3 — Harness-Controlled RLM

System 3 is the **primary academic contribution** of this dissertation. It wraps a custom JSON-command RLM inference loop with a three-component harness layer that addresses the weaknesses of unconstrained RLM execution.

**The Harness Layer comprises three components:**

**(a) ExecutionController**

Enforces hard limits on the number of REPL iterations (steps) and the total token budget per query. Tracks cumulative token consumption across all steps and halts execution when either limit is reached, ensuring predictable and bounded resource usage.

| Parameter | Default | Description |
|---|---|---|
| `max_steps` | 10 | Maximum REPL iterations before forced termination |
| `max_tokens` | 50,000 | Maximum cumulative tokens (input + output) per query |

**(b) LoopDetector**

Detects and prevents command repetition loops — a common failure mode where the RLM repeatedly issues semantically identical commands without progress. Uses **Jaccard similarity** over command token sets to identify near-duplicate commands.

If the similarity between the current command and any recent command exceeds the threshold (default: 0.90), the command is blocked and a loop-breaking instruction is injected into the conversation.

| Parameter | Default | Description |
|---|---|---|
| `similarity_threshold` | 0.90 | Jaccard similarity above which a command is flagged |
| Window size | Last 5 commands | Commands examined for similarity |

**(c) ResultCache**

An LRU (Least Recently Used) memoisation cache that stores the outputs of previously executed REPL commands. Before executing a command, the harness checks whether an identical `(command, params)` pair has been seen. A cache hit returns the stored result instantly, saving both latency and tokens.

| Parameter | Default | Description |
|---|---|---|
| Cache size | 128 entries | Maximum number of cached command results |
| Key | `(command, sorted_params)` | Normalized cache key |

**The custom JSON-command RLM loop:**

Unlike the official library's Python REPL, the custom loop uses a structured JSON protocol. The LLM outputs a command in JSON format: `{"command": "SEARCH", "params": {"query": "laptop"}}`. The harness parses this, checks the cache and loop detector, executes against the DataSource, and returns the result. This structured protocol gives the harness full introspection of every command before execution.

**Implemented in:** `src/harness/controller.py`, `src/harness/loop_detector.py`, `src/harness/cache.py`, `src/rlm/processor.py`

---

### 2.6 REPL Environment

The `REPLEnvironment` class serves as the command execution layer for the custom RLM loop (System 3). It receives parsed commands from the RLM processor, delegates them to the configured DataSource, and records an execution trace.

Each execution step is logged as a `TraceEntry` containing the step number, command name, parameters, output preview, success status, and a cache-hit flag. This trace is included in the final result dictionary and rendered in the Streamlit demo for interpretability.

**Implemented in:** `src/rlm/repl.py`

---

### 2.7 Benchmark and Evaluation Framework

A unified evaluation framework enables consistent benchmarking of all three systems across all configured use cases.

**BenchmarkQuestion dataclass:**

| Field | Type | Description |
|---|---|---|
| `qid` | `str` | Unique question identifier |
| `question` | `str` | Natural language question text |
| `keywords` | `list[str]` | Key terms expected in a correct answer |
| `category` | `str` | Question category (e.g., search, comparison, filter) |
| `score(answer)` | `float` | Keyword overlap score ∈ [0, 1] |

**Accuracy scoring:** Keyword-based scoring computes the fraction of expected `keywords` present in the answer text. While a proxy metric, this is consistent, reproducible, and domain-agnostic.

**Metrics collected per question per system:**

| Metric | Description |
|---|---|
| Accuracy | Keyword match fraction ∈ [0, 1] |
| Input tokens | Prompt tokens consumed |
| Output tokens | Completion tokens generated |
| Total tokens | Input + Output |
| Latency (s) | Wall-clock time for the full query |
| Steps | Number of REPL iterations executed |

**YAML-driven use case configuration:**

Each use case is defined in a `usecases/*.yaml` file specifying the data source type, LLM provider and model, and benchmark questions file. This enables switching use cases without code changes.

**Implemented in:** `src/evaluation/runner.py`, `src/evaluation/metrics.py`, `src/usecases/loader.py`

---

### 2.8 RLM Server — OpenAI-Compatible API

A **FastAPI-based HTTP server** exposes an OpenAI-compatible `/v1/chat/completions` endpoint backed by the official RLM library. This enables **drop-in replacement** of any LLM API call with an RLM-backed call by changing only the `base_url` in the client configuration.

**Message-to-RLM mapping (Mode 1 — Generic Long-Context):**

| OpenAI message role | RLM mapping |
|---|---|
| `system` message(s) + earlier turns | Context payload → REPL `context` variable |
| Last `user` message | `root_prompt` — the actual query |

**API Endpoints:**

| Endpoint | Method | Description |
|---|---|---|
| `/v1/chat/completions` | POST | Main inference endpoint (streaming supported) |
| `/v1/models` | GET | Lists available RLM model IDs |
| `/health` | GET | Health check with API key status |
| `/` | GET | Service information |

**Supported client integrations (zero code change):**

```python
# Python openai SDK
from openai import OpenAI
client = OpenAI(base_url="http://localhost:8080", api_key="any")

# LangChain
from langchain_openai import ChatOpenAI
llm = ChatOpenAI(base_url="http://localhost:8080", api_key="any", model="rlm")

# curl
curl http://localhost:8080/v1/chat/completions -d '{"model":"rlm","messages":[...]}'
```

Streaming is implemented using Server-Sent Events (SSE). Iteration progress notes are streamed as they complete, and the final answer is delivered as a terminal chunk.

**Implemented in:** `server/rlm_server.py`

---

### 2.9 Streamlit Demo Application

An interactive web application built with Streamlit demonstrates all three systems side-by-side on a live query. The demo supports all three configured use cases and provides:

- **Live Query tab:** Runs Baseline / RLM / Harness-RLM in parallel for any user query; displays answers, token counts, latency, and harness events (cache hits, loop blocks)
- **Benchmark tab:** Runs the full benchmark suite on demand and renders per-question accuracy and token usage comparisons with interactive Plotly charts
- **Execution Trace tab:** Step-by-step walkthrough of how the RLM and Harness-RLM processed a specific query, including each command, output preview, and harness interventions
- **Architecture tab:** System design overview
- **About tab:** Dissertation context and theoretical background

**Implemented in:** `app/demo.py`

---

## 3. FUNCTIONAL DESCRIPTION OF THE THREE-SYSTEM ARCHITECTURE

**Figure 2: Query Processing Flow — All Three Systems**

```
INPUT: User Query + Configured DataSource
─────────────────────────────────────────

SYSTEM 1 — Vanilla LLM Baseline
  Step 1: ds.get_full_context()        → Single large string (entire catalog/repo/docs)
  Step 2: Build single mega-prompt     → [system + context + query]
  Step 3: LLM.generate(prompt)         → Single inference call
  Step 4: Return answer
  ⚠ Context rot risk: attention decay over long context

SYSTEM 2 — RLM (official rlms library)
  Step 1: ds.get_full_context()        → Context payload for REPL variable
  Step 2: Build custom_tools dict      → execute_command(), list_commands(), get_summary()
  Step 3: RLM.completion(context, query) → Iterative REPL loop begins
    Loop (up to max_iterations):
      Model writes Python code in ```repl block
      REPL executes code: calls execute_command("SEARCH", query="...")
      Output printed to stdout, fed back to model
      Model inspects results, decides next step
    Loop ends: model sets answer["ready"] = True
  Step 4: Return result.response
  ✓ Only retrieves relevant data per iteration

SYSTEM 3 — Harness-RLM (JSON-command loop + harness)
  Step 1: Build system prompt from ds.description + ds.get_commands_prompt()
  Step 2: Begin RLM loop with ExecutionController
    Loop (up to max_steps, within max_tokens):
      a. LLM generates JSON command: {"command": "SEARCH", "params": {...}}
      b. ResultCache.check(command, params)
         → HIT:  return cached output instantly (no token cost)
         → MISS: continue
      c. LoopDetector.check(command, params)
         → LOOP DETECTED (Jaccard ≥ 0.90): inject loop-break, skip execution
         → OK: continue
      d. REPLEnvironment.execute(command, params)  →  DataSource.execute_command()
      e. Append result to conversation history
      f. ExecutionController.tick(tokens_used)
         → LIMIT EXCEEDED: break loop, force final answer
    Loop ends: command == "ANSWER" or limits reached
  Step 3: Return answer with trace, harness events, cache stats
  ✓ Bounded execution + loop prevention + memoisation
```

---

## 4. KEY TECHNICAL SPECIFICATIONS

| Parameter | Value | Description |
|---|---|---|
| **Primary LLM** | Gemini 2.5 Flash | Default model for all three systems |
| **RLM Library** | `rlms` (pip install rlms) | Official library, Zhang et al. 2025 |
| **RLM Backend** | Gemini Client | via `rlm.clients.gemini.GeminiClient` |
| **Max REPL iterations (System 2)** | 10 | Configurable via `rlm_max_iterations` |
| **Max steps (System 3)** | 10 | `RLM_MAX_STEPS` in config.py |
| **Max tokens per query** | 50,000 | `RLM_MAX_TOKENS` in config.py |
| **Loop detection threshold** | 0.90 | Jaccard similarity threshold |
| **Cache size** | 128 entries | LRU cache for REPL results |
| **Catalog size** | 50 products | Ecommerce benchmark dataset |
| **Benchmark questions** | 20 (ecommerce), 10 (codebase), 10 (confluence) | Per use case |
| **Accuracy metric** | Keyword overlap ∈ [0, 1] | Fraction of key terms in answer |
| **Python version** | 3.12 | Project runtime |
| **API server framework** | FastAPI + Uvicorn | OpenAI-compatible RLM server |
| **Demo framework** | Streamlit | Interactive benchmarking UI |
| **Config format** | YAML | Use case configuration files |

---

## 5. DESIGN CONSIDERATIONS

**5.1 DataSource Abstraction over Hardcoded Domain**

Early prototypes coupled the RLM loop directly to the ecommerce catalog. This was refactored into the `DataSource` abstract interface so that the same three inference systems can benchmark across ecommerce, codebase, and Confluence use cases without modification. This design choice is critical for demonstrating that the harness contribution is domain-agnostic.

**5.2 Official RLM Library for System 2**

The decision to use the official `rlms` library (rather than a custom reimplementation) for System 2 was deliberate: it ensures the RLM comparison is faithful to the paper's intended design, strengthening the academic validity of the benchmark.

**5.3 Separate Custom Loop for Harness (System 3)**

The harness requires full introspection of each command before execution — examining the command name and parameters to check the cache and detect loops. The official library's Python REPL does not expose per-iteration hooks at this level of granularity. Therefore, the custom JSON-command loop is retained for System 3, where the harness can inspect, intercept, and modify each step.

**5.4 Jaccard Similarity for Loop Detection**

Jaccard similarity over tokenised command strings was chosen because it is lightweight (no LLM call required), threshold-tunable, and effective at detecting paraphrase-level repetition. A threshold of 0.90 was selected empirically to block true loops while permitting legitimate similar-but-distinct commands (e.g., `SEARCH query="laptop"` followed by `SEARCH query="gaming laptop"`).

**5.5 OpenAI-Compatible Server for External Benchmarking**

The RLM server was designed to the OpenAI Chat Completions API specification so that external benchmark tools, LangChain chains, and production systems can be tested against RLM without any code changes — only `base_url` needs to change. This makes the dissertation contribution directly applicable to real-world evaluation scenarios.

**5.6 YAML-Driven Configuration**

Use case definitions are externalised to `usecases/*.yaml` to support rapid experimentation. Adding a new use case (e.g., a new codebase or document set) requires only a new YAML file and benchmark JSON — no code changes.

---

## 6. PROGRESS AND FUTURE PLAN

### 6.1 Work Completed (as of 21 June 2026)

| Module | Status | Key Deliverables |
|---|---|---|
| DataSource abstraction (`datasource.py`) | ✅ Complete | ABC with CommandResult, 3 implementations |
| LLM Backend abstraction (`llm_backend.py`) | ✅ Complete | ABC with Gemini + OpenAI backends |
| Ecommerce CatalogSource | ✅ Complete | 50 products, 6 commands, INDEX/SEARCH/READ/FILTER/COMPARE |
| CodebaseSource | ✅ Complete | Multi-repo file walker, GREP, line-range READ |
| ConfluenceSource | ✅ Complete | File-path and inline-content modes |
| System 1 — Vanilla LLM Baseline | ✅ Complete | Full context stuffing, token + latency tracking |
| System 2 — RLM (official `rlms` library) | ✅ Complete | GeminiClient, custom_tools, DataSource bridge |
| System 3 — Custom RLM loop | ✅ Complete | JSON-command protocol, REPL environment |
| ExecutionController (Harness) | ✅ Complete | Step + token budget enforcement |
| LoopDetector (Harness) | ✅ Complete | Jaccard similarity, configurable threshold |
| ResultCache (Harness) | ✅ Complete | LRU memoisation, cache stats |
| Harness controller (`controller.py`) | ✅ Complete | All 3 components integrated, trace output |
| YAML use case loader | ✅ Complete | `usecases/ecommerce.yaml`, `codebase.yaml`, `confluence.yaml` |
| Benchmark runner (`runner.py`) | ✅ Complete | `run_all()`, `run_from_session()`, comparison metrics |
| Streamlit demo (`app/demo.py`) | ✅ Complete | 5 tabs, all 3 systems, all 3 use cases |
| OpenAI-compatible RLM server | ✅ Complete | FastAPI, streaming SSE, drop-in usage |
| Ecommerce benchmark questions | ✅ Complete | 20 questions across 6 categories |
| Codebase benchmark questions | ✅ Complete | 10 generic code Q&A questions |
| Confluence benchmark questions | ✅ Complete | 10 documentation Q&A questions |

### 6.2 Remaining Plan

| Sl. No | Phase | Start Date | End Date | Work to be Done | Status |
|---|---|---|---|---|---|
| 1 | Literature Review | 25 Apr 2026 | 08 May 2026 | Context rot study, RLM paper, agentic system survey | **COMPLETED** |
| 2 | Baseline Development | 09 May 2026 | 22 May 2026 | Vanilla LLM system, data source pipeline, initial benchmarks | **COMPLETED** |
| 3 | RLM Implementation | 23 May 2026 | 12 Jun 2026 | Custom RLM loop, official library integration, multi-use-case architecture | **COMPLETED** |
| 4 | Harness Development | 13 Jun 2026 | 03 Jul 2026 | ExecutionController, LoopDetector, ResultCache, Harness-RLM controller | **IN PROGRESS** |
| 5 | Integration & RLM Server | 04 Jul 2026 | 17 Jul 2026 | End-to-end integration testing, OpenAI-compatible server validation, demo polish | PENDING |
| 6 | Experimentation | 18 Jul 2026 | 31 Jul 2026 | Full benchmark runs across all use cases, result analysis, charts, ablation studies | PENDING |
| 7 | Documentation | 01 Aug 2026 | 14 Aug 2026 | Final dissertation report, abstract, references, submission | PENDING |

---

## 7. ABBREVIATIONS

| Abbreviation | Full Form |
|---|---|
| ABC | Abstract Base Class |
| AI | Artificial Intelligence |
| API | Application Programming Interface |
| BITS | Birla Institute of Technology and Science |
| CLI | Command Line Interface |
| CPU | Central Processing Unit |
| DS | DataSource |
| ECC | Execution Control Component |
| FastAPI | Fast Application Programming Interface (Python web framework) |
| GPU | Graphics Processing Unit |
| HTML | HyperText Markup Language |
| HTTP | Hypertext Transfer Protocol |
| JSON | JavaScript Object Notation |
| LLM | Large Language Model |
| LRU | Least Recently Used |
| MIT | Massachusetts Institute of Technology (CSAIL) |
| ML | Machine Learning |
| MTech | Master of Technology |
| NLP | Natural Language Processing |
| OpenAI | Open Artificial Intelligence (company, also refers to API standard) |
| Q&A | Question and Answering |
| RAG | Retrieval-Augmented Generation |
| REPL | Read-Eval-Print Loop |
| RLM | Recursive Language Model |
| RoPE | Rotary Positional Embedding |
| SDK | Software Development Kit |
| SSE | Server-Sent Events |
| UI | User Interface |
| WILP | Work Integrated Learning Programmes |
| YAML | YAML Ain't Markup Language |
