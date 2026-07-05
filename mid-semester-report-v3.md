# Context-Aware Harness Framework for Recursive Language Models: Measuring and Mitigating Context Rot in Long-Context AI Agents

**BITS ZG628T: Dissertation**

by

**Devasish Ghosh**
**2024AA05609**

Dissertation work carried out at

**Flipkart Internet Pvt Ltd., Bengaluru, Karnataka, India**

Submitted in partial fulfilment of **MTech in Artificial Intelligence and Machine Learning** degree programme

Under the Supervision of

**Saovik Singh**
**Flipkart Internet Pvt Ltd., Bengaluru, Karnataka, India**

**BIRLA INSTITUTE OF TECHNOLOGY AND SCIENCE**
**PILANI (RAJASTHAN)**

**July, 2026**

---

## ABSTRACT

Large Language Models degrade when their input grows very long. Tokens that appeared early in the context receive weaker attention as the sequence extends, causing the model to lose track of earlier facts. This is called context rot, and it is not a configuration issue — it is a fundamental consequence of how attention mechanisms work under long inputs.

Recursive Language Models, proposed by Zhang et al. (arXiv:2512.24601), address this by replacing the single large prompt with an iterative loop. Rather than reading everything at once, the model reads a small piece, decides what to look at next, executes a command, sees the result, and repeats. This keeps individual inputs short and avoids the attention decay that causes context rot.

This dissertation introduces the Context-Aware Harness Framework (CAHF), a novel framework that wraps Recursive Language Model execution with intelligent governance. CAHF is the original contribution of this work. It consists of six modules: a Context Analyzer, an Adaptive Planner, a Recursive Executor, a Memory Manager, an Execution Controller, and a Loop Detector. The framework is the first to introduce a dedicated measurement tool called the Context Rot Index (CRI), a composite metric that quantifies how much context rot has occurred in a given query — covering information loss, execution waste through repetitive commands, and redundant retrieval.

Three systems are built and compared: a vanilla LLM baseline that sends the full context in one prompt, an RLM using the official library from the paper's author, and CAHF-RLM which applies the full framework. All three are evaluated across multiple domains, with the primary validation on a real open-source codebase to simulate the developer agent use case relevant to Flipkart's engineering context. CRI is reported for each system, making the improvement quantitatively verifiable rather than anecdotal.

---

**Signature of the Student**

Name: Devasish Ghosh

Date:

Place: Bengaluru

---

**Signature of the Supervisor**

Name: Saovik Singh

Date:

Place: Bengaluru

---

## CONTENTS

| Section | Title |
|---|---|
| 1 | Research Contribution |
| 1.1 | Original Contribution Statement |
| 1.2 | What Is Novel |
| 1.3 | How CAHF Extends the RLM Paper |
| 2 | System Architecture Overview |
| 3 | Context Rot Index (CRI) |
| 3.1 | Motivation |
| 3.2 | Formula and Components |
| 3.3 | Weight Rationale |
| 3.4 | Interpretation Scale |
| 3.5 | Cross-System CRI Comparison |
| 3.6 | Running CRI for Mid-Query Adaptation |
| 4 | Context-Aware Harness Framework (CAHF) |
| 4.1 | Architecture Overview |
| 4.2 | Context Analyzer |
| 4.3 | Adaptive Planner |
| 4.4 | Recursive Executor |
| 4.5 | Memory Manager |
| 4.6 | Execution Controller and Loop Detector |
| 4.7 | Output Evaluator |
| 5 | Supporting Modules |
| 5.1 | DataSource Abstraction |
| 5.2 | LLM Backend Abstraction |
| 5.3 | System 1 — Vanilla LLM Baseline |
| 5.4 | System 2 — RLM using the Official Library |
| 5.5 | REPL Environment |
| 5.6 | Benchmark and Evaluation Framework |
| 5.7 | RLM Server |
| 6 | How the Three Systems Process a Query |
| 7 | Technical Specifications |
| 8 | Design Decisions |
| 9 | Progress and Plan |
| 10 | Abbreviations |

---

## 1. RESEARCH CONTRIBUTION

### 1.1 Original Contribution Statement

The original contribution of this dissertation is the design, implementation, and empirical evaluation of the **Context-Aware Harness Framework (CAHF)** and its associated measurement tool, the **Context Rot Index (CRI)**.

In one sentence: **CAHF is a novel AI systems architecture that augments Recursive Language Models with context-aware execution governance, and CRI is the metric that makes its effectiveness measurable.**

This answers the central question an examiner would ask: "What have you contributed that did not exist before?" The answer is twofold. First, no prior work defines a metric that directly quantifies context rot during query execution — CRI fills that gap. Second, no prior architecture makes an RLM self-aware of its own execution health and adaptive in response — CAHF fills that gap.

### 1.2 What Is Novel

The RLM paper by Zhang et al. proposes the iterative read-execute loop and demonstrates that it improves accuracy on long-context tasks. The paper does not introduce any mechanism for the model to detect whether it is looping uselessly, whether it has already retrieved a result it is asking for again, or whether its execution is degrading in quality. It also provides no metric for quantifying how much context rot has occurred.

This dissertation introduces three things that are absent from prior work:

**CRI — Context Rot Index.** A composite measurement that quantifies context rot across three observable dimensions: information loss (via accuracy), execution waste (via repetitive command detection), and context bloat (via redundant retrieval). CRI gives a single number that expresses how much a system suffers from context rot on a given query. It can be computed for any system, making cross-system comparison objective.

**Context Analyzer.** A module that computes CRI continuously during query execution, maintaining a running estimate that does not require the final answer. This enables real-time awareness of execution health rather than only post-hoc evaluation.

**Adaptive Planner.** A module that reads the running CRI signal and emits execution advisories — CONTINUE, BROADEN, FORCE_CONCLUDE, or REFRESH — based on configurable thresholds. The planner turns passive monitoring into active governance.

### 1.3 How CAHF Extends the RLM Paper

The relationship between this work and the Zhang et al. paper is an extension, not a replication. The RLM paper establishes the iterative execution model. CAHF adds an intelligence layer on top of that model. The difference can be summarized as:

**Without CAHF:** the model reads, executes, and repeats — indefinitely, without any awareness of whether it is making progress.

**With CAHF:** the harness monitors every step, measures whether rot is occurring, and adjusts the strategy before the model wastes more budget on a degrading execution path.

This is analogous to the difference between a program that runs and a program that runs under a profiler that can pause it, report its state, and recommend a different execution path.

---

## 2. SYSTEM ARCHITECTURE OVERVIEW

The project compares three systems that answer the same query using different approaches. All three are built on the same DataSource and LLM Backend interfaces, so the comparison is fair — the only variable is the inference strategy.

```mermaid
graph TD
    UQ([User Query])

    UQ --> S1[System 1 — Vanilla LLM Baseline]
    UQ --> S2[System 2 — RLM: official rlms library]
    UQ --> S3[System 3 — CAHF-RLM]

    subgraph CAHF_BOX["Context-Aware Harness Framework (CAHF)"]
        CA[Context Analyzer]
        AP[Adaptive Planner]
        RE[Recursive Executor]
        MM[Memory Manager]
        EC[Execution Controller]
        LD[Loop Detector]
    end

    S3 --> CAHF_BOX

    S1 --> DS[DataSource Interface]
    S2 --> DS
    CAHF_BOX --> DS

    DS --> C1[CatalogSource]
    DS --> C2[CodebaseSource]
    DS --> C3[ConfluenceSource]

    S1 --> LB[LLM Backend Interface]
    S2 --> LB
    S3 --> LB

    LB --> G[GeminiBackend]
    LB --> O[OpenAIBackend]

    S1 --> OE1[Output Evaluator + CRI]
    S2 --> OE2[Output Evaluator + CRI]
    S3 --> OE3[Output Evaluator + CRI]
```

System 3 is the main contribution. Systems 1 and 2 are comparison baselines. CRI is computed for all three after each query, which means the comparison table includes a quantitative rot score rather than only an accuracy number.

---

## 3. CONTEXT ROT INDEX (CRI)

### 3.1 Motivation

Accuracy scores tell you whether a system got the right answer. They do not tell you *why* it failed, or *how much* context rot was responsible for the failure. A system could have low accuracy for many reasons: a bad prompt, an unhelpful data source, or genuine attention decay. Without a dedicated metric, it is impossible to say which factor dominates.

CRI solves this by directly measuring three observable symptoms of context rot during execution. It is a number, not a judgment. It is reproducible, computable without human annotation, and applicable to any LLM system that processes long contexts iteratively.

### 3.2 Formula and Components

```
CRI  =  α · ΔAccuracy  +  β · LoopRatio  +  γ · RedundancyRatio

      ΔAccuracy       =  1 − keyword_accuracy_score
      LoopRatio       =  detected_loops ÷ max_steps
      RedundancyRatio =  cache_hits ÷ total_commands

      α = 0.50   (accuracy loss weight)
      β = 0.30   (execution waste weight)
      γ = 0.20   (redundancy weight)

      Constraint:  α + β + γ = 1.0
      Range:       CRI ∈ [0, 1]
```

**ΔAccuracy (information loss):** This is the primary signal. A system that correctly identifies all key facts in its answer has an accuracy score of 1.0, contributing 0 to CRI. A system that misses all key facts contributes the full alpha weight of 0.50 to CRI. This term directly captures the consequence of context rot — the model forgot or failed to retrieve information that was present in the data source.

**LoopRatio (execution waste):** When a system issues a command it has already issued, or near-identical commands in sequence, this is a sign that the model has lost track of what it has already done. This is a symptom of context rot: as the conversation grows long, the model forgets its own earlier actions. LoopRatio is the fraction of the step budget consumed by such repetitive commands. A system that uses 3 of its 10 steps on loops has a LoopRatio of 0.30.

**RedundancyRatio (context bloat):** When the same command and parameters are issued multiple times, it suggests the model is re-exploring territory it has already covered. The ResultCache catches these repeat calls. RedundancyRatio is the fraction of commands that were cache hits. A high ratio means the model is repeatedly asking for information it already received, which is a form of context rot caused by forgetting earlier results.

### 3.3 Weight Rationale

The accuracy term carries the highest weight because it directly measures the consequence of context rot from the user's perspective — a wrong or incomplete answer. The loop and redundancy terms carry smaller weights because they are process signals rather than outcome signals. A system could loop and still produce a correct answer if the loops did not consume too much budget. The specific values — 0.50, 0.30, 0.20 — were chosen to reflect this priority ordering while ensuring the metric stays interpretable. Future work can tune these weights per domain using ablation studies.

### 3.4 Interpretation Scale

| CRI Range | Severity | Meaning |
|---|---|---|
| 0.00 – 0.29 | Low | Healthy execution. Minimal context rot detected. |
| 0.30 – 0.59 | Moderate | Noticeable rot. Some loops or accuracy loss. Monitor. |
| 0.60 – 1.00 | High | Severe rot. CAHF intervention is triggered. |

### 3.5 Cross-System CRI Comparison

CRI is designed to be comparable across all three systems in this dissertation, not only for CAHF-RLM. For each system, the three components are computed as follows.

| Component | Baseline (System 1) | RLM (System 2) | CAHF-RLM (System 3) |
|---|---|---|---|
| ΔAccuracy | measured | measured | measured |
| LoopRatio | 0 (single call, no loop) | 0 (library does not expose loop events) | from LoopDetector |
| RedundancyRatio | 0 (no cache) | 0 (no cache) | from ResultCache |

The baseline CRI is driven almost entirely by its accuracy term. Since the baseline feeds the entire context in one prompt and suffers the most from attention decay, it tends to have the highest ΔAccuracy and therefore the highest CRI. The RLM reduces CRI by improving accuracy through iterative retrieval, but gains no benefit from loop or redundancy control. CAHF-RLM achieves the lowest CRI by improving accuracy and additionally controlling loops and redundancy.

The improvement formula is:

```
CRI_Improvement(A → B)  =  (CRI_A − CRI_B)  ÷  CRI_A  ×  100%
```

For example, if Baseline CRI is 0.72 and CAHF-RLM CRI is 0.19, the improvement is (0.72 − 0.19) / 0.72 × 100 = 73.6%. This is the headline number the dissertation aims to report after experiments are complete.

### 3.6 Running CRI for Mid-Query Adaptation

A post-hoc CRI is computed after the query completes, when the final accuracy score is available. But CAHF also needs a real-time signal during execution, before the answer is known. For this, a running CRI estimate is computed at each step using only the loop and redundancy terms, renormalized to keep the result in [0, 1]:

```
Running_CRI  =  (β · LoopRatio_t  +  γ · RedundancyRatio_t)  ÷  (β + γ)

where:
  LoopRatio_t       =  loops_so_far ÷ steps_so_far
  RedundancyRatio_t =  cache_hits_so_far ÷ commands_so_far
```

The Adaptive Planner reads this running estimate at each step and decides whether to intervene. The running CRI history is stored and included in the result, which makes it possible to plot how rot evolved during the execution of a single query.

---

## 4. CONTEXT-AWARE HARNESS FRAMEWORK (CAHF)

### 4.1 Architecture Overview

CAHF is a six-module framework that governs the execution of an RLM. Each module has a single responsibility, and the modules are connected in a feedback loop where the Context Analyzer monitors execution health, the Adaptive Planner acts on that signal, and the Recursive Executor carries out the adjusted plan.

```mermaid
graph LR
    UQ([User Query]) --> RE

    subgraph CAHF["CAHF — Context-Aware Harness Framework"]
        RE["Recursive Executor\n(JSON command loop)"]
        EC["Execution Controller\n(step and token limits)"]
        LD["Loop Detector\n(Jaccard similarity)"]
        MM["Memory Manager\n(LRU ResultCache)"]
        CA["Context Analyzer\n(computes CRI)"]
        AP["Adaptive Planner\n(issues advisories)"]

        RE -->|step tick| EC
        RE -->|command check| LD
        RE <-->|cache get/put| MM
        RE -->|execution trace| CA
        CA -->|running CRI| AP
        AP -->|CONTINUE / BROADEN /\nFORCE_CONCLUDE / REFRESH| RE
    end

    RE <-->|commands and results| DS[DataSource Interface]
    RE <-->|generate and count tokens| LLM[LLM Backend]
    RE --> OE[Output Evaluator]
    OE --> OUT(["Final Answer\n+ CRI Score\n+ Trace"])
```

The loop from RE → CA → AP → RE is what makes CAHF different from a plain harness. Without this loop, the system would have execution limits and loop detection, but no real-time awareness of how context rot is evolving during the query. The feedback loop closes the gap.

### 4.2 Context Analyzer

The Context Analyzer is one of the two new modules introduced by this dissertation. It implements two computation modes.

In **post-hoc mode**, it computes the full CRI formula once the query answer has been evaluated. This gives the final CRI score used in the benchmark comparison table.

In **running mode**, it computes a partial CRI at every step of execution, using only the loop ratio and redundancy ratio (since accuracy is not yet known). It maintains a history of these per-step values, which allows the Adaptive Planner to detect not just the current state but also whether rot is accelerating.

The Context Analyzer is stateless between queries — each query gets a fresh instance. This keeps the measurement clean and prevents one query's execution pattern from influencing another's.

### 4.3 Adaptive Planner

The Adaptive Planner is the second new module introduced by this dissertation. It acts as a decision layer between the Context Analyzer's observations and the Recursive Executor's behavior.

At each step, the planner receives four inputs: the running CRI, the steps remaining, the current loop ratio, and the current redundancy ratio. It applies a priority-ordered rule set to determine which advisory to issue.

```mermaid
flowchart TD
    IN([Step inputs:\nrunning CRI, steps remaining,\nloop ratio, redundancy ratio])

    IN --> P1{Steps remaining ≤ 2\nAND running CRI ≥ 0.55?}
    P1 -- Yes --> A1[FORCE_CONCLUDE\n— inject conclude-now message]
    P1 -- No --> P2{Loop ratio ≥ 0.40?}
    P2 -- Yes --> A2[BROADEN\n— inject try-different-approach message]
    P2 -- No --> P3{Redundancy ratio ≥ 0.50?}
    P3 -- Yes --> A3[REFRESH\n— set bypass-cache flag for next step]
    P3 -- No --> A4[CONTINUE\n— no intervention]

    A1 --> OUT([Advisory returned to Recursive Executor])
    A2 --> OUT
    A3 --> OUT
    A4 --> OUT
```

The planner is advisory, not commanding. The Recursive Executor applies each advisory by injecting a message into the LLM conversation or adjusting cache behavior, but it never forces the LLM into a fixed action. This means the LLM retains agency to override the hint if it has good reason.

The four advisory types are:

**CONTINUE** means execution is healthy and nothing needs to change. This is the most common advisory and results in no extra messages being added to the conversation.

**BROADEN** is issued when the loop ratio is high enough that the system is clearly getting stuck. The executor injects a message into the conversation telling the model that its recent commands have been repetitive and it should try a fundamentally different approach. This differs from the LoopDetector's intervention, which only fires on near-identical specific commands — BROADEN fires earlier, based on a broader pattern.

**FORCE_CONCLUDE** is the most urgent advisory. It fires when the step budget is nearly exhausted and rot is already high. At this point, adding more retrieval steps is unlikely to help, and the planner instructs the model to synthesize what it already has and issue an ANSWER command immediately.

**REFRESH** is a cache-level intervention. It fires when the redundancy ratio is high enough to suggest the model is not learning from its own previous results. For the next command only, the ResultCache is bypassed, forcing a fresh execution even if the result is already stored. This can break a pattern where stale cached results are reinforcing the model's confused retrieval strategy.

### 4.4 Recursive Executor

The Recursive Executor is the core inference loop. It asks the LLM to output a JSON object with a command name and parameters, interprets the response, routes it through the harness components, executes the command against the DataSource, and feeds the result back into the conversation. This cycle continues until the model issues an ANSWER command or the budget is exhausted.

The JSON-command protocol is intentional. The official RLM library uses a Python REPL, which means the model writes arbitrary Python code. That is flexible, but it makes it impossible to intercept the command before it executes. The JSON protocol gives the harness a clean interception point at every step — it sees exactly what command was requested, can check it against the cache and the loop detector, and can decide whether to execute, return a cached result, or block the command entirely.

### 4.5 Memory Manager

The Memory Manager is a Least Recently Used cache that stores the result of every command the executor runs. It is keyed on the command name and the sorted parameter set, so two calls with the same parameters in a different order still resolve to the same cache entry.

When the LLM requests a command that is already in the cache, the stored result is returned immediately. No call to the DataSource is made. No tokens are spent on a second execution. The result is annotated as a cache hit in the execution trace.

The cache is scoped to a single query. It resets between queries, which prevents results from one context from polluting another.

### 4.6 Execution Controller and Loop Detector

The Execution Controller tracks two resource dimensions: the number of steps taken and the total tokens consumed. Before each step, it checks whether either limit has been reached. If it has, the loop stops and the model is asked to produce its best answer with whatever information it has gathered.

The Loop Detector maintains a history of every command issued during the query. Before a new command is executed, it computes the Jaccard similarity between the new command's token set and every previous command's token set. Jaccard similarity is the size of the intersection divided by the size of the union of the two token sets. If the similarity exceeds 0.90, the command is blocked as a near-duplicate and the model receives a message instructing it to try something different.

Jaccard similarity was chosen over exact matching because the model rarely issues exactly the same command twice — it usually varies the wording slightly. Word-set overlap catches semantic repetition without requiring an additional LLM call for judgment.

### 4.7 Output Evaluator

The Output Evaluator runs after the query completes. It computes the keyword accuracy score by counting what fraction of the expected key terms appear in the final answer. It then passes this score to the Context Analyzer along with the execution statistics — loop count, max steps, cache hits, total commands — to compute the final post-hoc CRI.

The Output Evaluator does not directly affect execution. It is a pure measurement component whose outputs go into the benchmark comparison table.

---

## 5. SUPPORTING MODULES

### 5.1 DataSource Abstraction

The DataSource is the layer that knows about the actual data being queried. It is defined as an abstract base class so that any domain can be plugged in by implementing a fixed set of methods. The three systems use this interface to retrieve context and execute commands without knowing anything about the underlying data.

Three data sources have been implemented.

**CatalogSource** wraps a synthetic ecommerce product catalog with 50 products across eight categories. It supports commands for indexing, searching, reading a product by ID, filtering by category or price range, and comparing two products. This is one of the benchmark domains.

**CodebaseSource** walks one or more directory paths at startup and builds an index of all files by size, line count, and extension. It supports searching by keyword, reading a specific file with optional line range, filtering by extension or directory, and running a regex grep across all indexed files. This is the primary benchmark domain for the open-source codebase validation.

**ConfluenceSource** accepts documentation pages as Markdown file paths or as inline title-and-content dictionaries. It supports searching by keyword, reading a specific page, and filtering by tag or title. This is used for the documentation lookup benchmark.

### 5.2 LLM Backend Abstraction

The LLM Backend wraps the actual model API behind a common interface. Two backends are implemented.

**GeminiBackend** uses the google-genai SDK and defaults to gemini-2.5-flash. **OpenAIBackend** uses the openai Python package with tiktoken for token counting. Both accept the same internal conversation format and convert it to the API's native format before making the call. Switching between providers for an entire benchmark run is a one-line change in the YAML configuration file.

### 5.3 System 1 — Vanilla LLM Baseline

The baseline collects the entire context from the DataSource in one call, builds a single prompt by concatenating the system instructions, the full context, and the user query, and makes one LLM call. Its purpose is to demonstrate what context rot looks like in practice. As the data source grows, the model's ability to answer questions about information that appeared early in the prompt degrades measurably. The baseline is the reference point against which Systems 2 and 3 are compared.

### 5.4 System 2 — RLM using the Official Library

System 2 uses the official rlms library written by Alex Zhang, the lead author of the RLM paper. This is important for academic credibility: the comparison is against the real implementation, not a student-written approximation. The library manages an iterative loop where the model writes Python code, the library executes it in a real Python REPL, and the output is fed back to the model. Custom tool functions that wrap the DataSource are injected into the REPL namespace so the model can call them directly.

### 5.5 REPL Environment

The REPL Environment is the execution layer for System 3. When the harness routes a command to it, the REPL Environment delegates to the DataSource and returns a CommandResult object with a success flag and text output. It also maintains a running trace of every step — what command was issued, what parameters were passed, a short preview of the output, and whether it came from the cache. This trace is included in the final result and is visible in the benchmark output.

### 5.6 Benchmark and Evaluation Framework

The benchmark framework runs all three systems on the same set of questions and records results in a consistent format. Each question has an ID, question text, category, and a list of key terms that should appear in a correct answer. Scoring is done by counting what fraction of the key terms are present in the answer. CRI is then computed for each result using the formula from Section 3.

Use cases are configured through YAML files stored in the usecases directory. A YAML file specifies the DataSource type, the LLM provider, and the benchmark question file. Switching between ecommerce, codebase, and Confluence benchmarks is a matter of loading a different YAML file.

Three question sets are currently available: 20 ecommerce questions, 10 codebase questions about an internal synthetic repository, and 10 Confluence documentation questions. The primary open-source codebase benchmark with 25 to 30 questions is being prepared for the main experimental phase.

### 5.7 RLM Server

An HTTP server wraps the official RLM into an API that looks exactly like the OpenAI Chat Completions API. Any existing code that calls an LLM through the standard API can switch to using an RLM by changing only the server address. The system message content becomes the context payload, and the last user message becomes the query. Streaming is supported so callers can see iteration progress notes as the RLM runs rather than waiting for the full result.

---

## 6. HOW THE THREE SYSTEMS PROCESS A QUERY

To make the differences concrete, here is how each system handles the question: "Which files implement the retry logic and how does it interact with the task queue?"

This question would be asked against a codebase data source — for example, an open-source task queue project. It requires understanding relationships between files, which cannot be answered correctly without reading multiple specific parts of the codebase.

**System 1** takes all indexed files and writes them into a single prompt. If the codebase has 80 files averaging 200 lines each, this is a very long context. The model must hold all of it in attention to find the relevant parts. It will likely produce a partially correct answer, missing connections between files that appeared too far apart in the context.

**System 2** starts with a summary of the codebase in its context variable. On the first iteration, the model writes Python code to search for files containing "retry". It finds a few candidates and reads them. On the next iteration, it searches for task queue references. It finds the connection and sets the answer variable.

**System 3** follows the same iterative pattern but with the JSON-command protocol and CAHF watching every step. The full execution flow for System 3 is shown below.

```mermaid
flowchart TD
    A([Query received]) --> B[Build prompt with DataSource commands documentation]
    B --> C{Execution Controller:\nstep limit and token budget OK?}
    C -- Budget exhausted --> FIN[Request best-effort final answer from LLM]
    FIN --> Z(["Return: Answer + CRI + Trace"])

    C -- OK --> D[LLM generates JSON command]
    D --> E{LoopDetector:\nJaccard similarity ≥ 0.90?}
    E -- Loop detected --> F[Block command, inject loop-break message]
    F --> C

    E -- OK --> G{ResultCache:\nSame command and params seen before?\nAND bypass flag not set}
    G -- Cache hit --> H[Return cached result instantly]
    H --> I
    G -- Cache miss --> I[Execute command on DataSource]
    I --> J{Command is ANSWER?}
    J -- Yes --> Z
    J -- No --> K[Append result to LLM conversation]

    K --> L[Context Analyzer:\ncompute running CRI at this step]
    L --> M{Adaptive Planner:\ncheck thresholds and issue advisory}

    M -- CONTINUE --> C
    M -- BROADEN --> N[Inject broadening hint into conversation]
    N --> C
    M -- FORCE_CONCLUDE --> O[Inject conclude-now message into conversation]
    O --> C
    M -- REFRESH --> P[Set bypass-cache flag for next step]
    P --> C
```

The sequence diagram below shows a specific interaction for a three-step query.

```mermaid
sequenceDiagram
    participant User
    participant CAHF as CAHF Harness
    participant LLM as LLM Backend
    participant DS as DataSource
    participant CA as Context Analyzer
    participant AP as Adaptive Planner

    User->>CAHF: Query
    CAHF->>LLM: System prompt + query
    LLM-->>CAHF: {"command": "SEARCH", "params": {"query": "retry logic"}}
    CAHF->>DS: execute SEARCH
    DS-->>CAHF: [retry.py, queue_worker.py]
    CAHF->>CA: compute_running(loops=0, steps=1, hits=0, cmds=1)
    CA-->>AP: running_CRI = 0.00
    AP-->>CAHF: CONTINUE
    CAHF->>LLM: Results — steps left 9

    LLM-->>CAHF: {"command": "READ", "params": {"file": "retry.py"}}
    CAHF->>DS: execute READ
    DS-->>CAHF: [file contents]
    CAHF->>CA: compute_running(loops=0, steps=2, hits=0, cmds=2)
    CA-->>AP: running_CRI = 0.00
    AP-->>CAHF: CONTINUE
    CAHF->>LLM: Results — steps left 8

    LLM-->>CAHF: {"command": "ANSWER", "params": {"answer": "..."}}
    CAHF-->>User: Final answer + CRI score + execution trace
```

---

## 7. TECHNICAL SPECIFICATIONS

| Parameter | Value |
|---|---|
| Primary LLM | Gemini 2.5 Flash |
| RLM Library (System 2) | rlms (pip install rlms), Zhang et al. 2025 |
| RLM Backend in official library | GeminiClient |
| Maximum steps per query (System 2) | 10 |
| Maximum steps per query (System 3 — CAHF) | 10 |
| Maximum tokens per query (System 3 — CAHF) | 50,000 |
| Loop detection similarity threshold | 0.90 (Jaccard) |
| Result cache size | 50 entries (LRU) |
| CAHF — Context Analyzer: alpha weight | 0.50 |
| CAHF — Context Analyzer: beta weight | 0.30 |
| CAHF — Context Analyzer: gamma weight | 0.20 |
| CAHF — Adaptive Planner: CRI high threshold | 0.55 |
| CAHF — Adaptive Planner: BROADEN loop ratio | 0.40 |
| CAHF — Adaptive Planner: REFRESH redundancy | 0.50 |
| CAHF — Adaptive Planner: FORCE_CONCLUDE steps | ≤ 2 remaining |
| Ecommerce catalog size | 50 products, 8 categories |
| Ecommerce benchmark questions | 20 |
| Codebase benchmark questions (synthetic) | 10 |
| Confluence benchmark questions | 10 |
| Open-source codebase benchmark (planned) | 25–30 questions |
| Accuracy metric | Keyword overlap score in [0, 1] |
| CRI metric | Composite in [0, 1] — lower is better |
| CRI improvement metric | (CRI_A − CRI_B) / CRI_A × 100% |
| Use case configuration format | YAML |
| Python version | 3.12 |
| RLM Server framework | FastAPI with Uvicorn |

---

## 8. DESIGN DECISIONS

A few choices made during implementation are worth explaining, because they reflect decisions that affect the dissertation's academic claims.

**Why define CRI as a composite metric rather than a single term?**
A single term like accuracy already exists and is widely used. CRI is novel because it captures execution pathology — the *process* of context rot, not just the outcome. Loops and redundancy are symptoms that appear during execution, before the final answer is known. By combining them with accuracy into one score, CRI gives a richer picture. If a system produces a correct answer after ten loops, its accuracy is good but its CRI will still be moderate, reflecting the waste incurred. This distinction matters for system design: you want systems that are both accurate and efficient.

**Why keep the DataSource abstraction?**
The first prototype hard-coded the RLM loop to the ecommerce catalog. When the requirement to validate on an open-source codebase arose, the only clean path was to define a formal interface. Now any domain can be added by implementing the interface — nothing in the harness or the inference loop changes. This decision also makes the dissertation's evaluation more convincing: the same CAHF framework is being tested against fundamentally different data shapes, which makes the results more generalizable.

**Why use the official rlms library for System 2?**
Using the author's own library is better from a research standpoint because it removes any argument that the RLM comparison was implemented incorrectly. If CAHF-RLM outperforms plain RLM, no examiner can claim it is because System 2 was a bad implementation. The library also supports Gemini natively, which keeps the LLM backend consistent across all three systems.

**Why maintain a separate custom loop for System 3?**
The official library runs Python code inside a REPL. The CAHF harness needs to inspect every command before it is executed — to run it through the loop detector, the cache, and the context analyzer. The library does not expose per-command hooks at that level of granularity. A custom JSON-command loop in System 3 gives the harness complete control over every step.

**Why Jaccard similarity rather than exact matching for the LoopDetector?**
The model rarely issues exactly the same command twice. It usually varies the wording slightly — "search for retry" becomes "search for retry logic" — which is still a semantic loop. Jaccard similarity over word sets catches these near-duplicates without requiring an additional LLM call. It is fast, deterministic, and has zero token cost.

**Why is the ResultCache scoped to one query?**
Cross-query caching would introduce a subtle bug: a result retrieved in an earlier query might be returned in a later query for the same command and parameters, even though the data source may have changed, or the context of the question is different enough that the earlier result is misleading. Scoping to one query avoids this while still delivering the intra-query savings the cache is designed for.

**Why choose an open-source codebase for the primary validation domain?**
The Flipkart-relevant use case is a developer agent that answers questions about a large internal codebase. Using an internal Flipkart codebase is not feasible for a public dissertation. An open-source project with equivalent structural complexity — multiple modules, deep interdependencies, cross-file relationships — is a valid proxy. The open-source nature also means the evaluation is fully reproducible by the examiner.

---

## 9. PROGRESS AND PLAN

### 9.1 What Has Been Done

As of 4 July 2026, the following components are complete and working end to end.

The DataSource abstraction and all three implementations (CatalogSource, CodebaseSource, ConfluenceSource) are complete. The LLM Backend abstraction with Gemini and OpenAI backends is complete. All three inference systems are implemented. The CAHF harness with ExecutionController, LoopDetector, and ResultCache is complete. The two new CAHF components — Context Analyzer and Adaptive Planner — have been implemented and integrated into the System 3 inference loop. The Context Rot Index is defined, formalized, and implemented. CRI is now computed and recorded for all three systems in every benchmark run. The benchmark runner, YAML configuration loader, and all three benchmark question sets are ready. The OpenAI-compatible RLM server is complete and tested.

### 9.2 Remaining Plan

| Phase | Start Date | End Date | Work | Status |
|---|---|---|---|---|
| Phase 1: Literature Review | 25 Apr 2026 | 08 May 2026 | Study context rot, RLM paper, agentic system survey | Completed |
| Phase 2: Baseline Development | 09 May 2026 | 22 May 2026 | Vanilla LLM system, data pipeline, initial benchmarks | Completed |
| Phase 3: RLM Implementation | 23 May 2026 | 12 Jun 2026 | Custom RLM loop, official library integration, multi-use-case architecture | Completed |
| Phase 4: CAHF Development | 13 Jun 2026 | 04 Jul 2026 | ExecutionController, LoopDetector, ResultCache, Context Analyzer, Adaptive Planner, CRI definition | Completed |
| Phase 5: OSS Codebase Setup | 05 Jul 2026 | 17 Jul 2026 | Select open-source project, create 25–30 benchmark questions, run initial comparison | In Progress |
| Phase 6: Experimentation | 18 Jul 2026 | 31 Jul 2026 | Full benchmark runs across all domains, CRI comparison table, ablation studies on CAHF thresholds | Pending |
| Phase 7: Documentation | 01 Aug 2026 | 14 Aug 2026 | Final dissertation report, related work chapter, references, submission | Pending |

---

## 10. ABBREVIATIONS

| Abbreviation | Full Form |
|---|---|
| ABC | Abstract Base Class |
| AI | Artificial Intelligence |
| API | Application Programming Interface |
| BITS | Birla Institute of Technology and Science |
| BROADEN | Adaptive Planner advisory: try different commands |
| CAHF | Context-Aware Harness Framework |
| CRI | Context Rot Index |
| FORCE_CONCLUDE | Adaptive Planner advisory: issue ANSWER immediately |
| GPU | Graphics Processing Unit |
| HTTP | Hypertext Transfer Protocol |
| JSON | JavaScript Object Notation |
| LLM | Large Language Model |
| LRU | Least Recently Used |
| ML | Machine Learning |
| MTech | Master of Technology |
| NLP | Natural Language Processing |
| OSS | Open-Source Software |
| Q and A | Question and Answering |
| RAG | Retrieval-Augmented Generation |
| REFRESH | Adaptive Planner advisory: bypass cache for one step |
| REPL | Read-Eval-Print Loop |
| RLM | Recursive Language Model |
| RoPE | Rotary Positional Embedding |
| SDK | Software Development Kit |
| SSE | Server-Sent Events |
| WILP | Work Integrated Learning Programmes |
| YAML | YAML Ain't Markup Language |
