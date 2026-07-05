# Recursive Language Models (RLM) to Mitigate Context Rot in AI Agents: A Harness-Based Approach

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

**June, 2026**

---

## ABSTRACT

Large Language Models have become a core building block in modern AI systems. They power chatbots, document analysis tools, code assistants, and agentic pipelines. One problem that has become increasingly visible as these systems scale is what researchers call context rot. When the input given to an LLM grows very long, the model starts to lose track of information it saw earlier. This is not a configuration issue — it is a fundamental property of how attention mechanisms work. Tokens far apart in the input carry weaker attention weights, so earlier context gradually fades.

This project looks at that problem specifically in the context of AI agents at Flipkart, where long product catalogs, large codebases, and extensive documentation pages are routinely fed into LLM-based systems. The goal is to measure how badly context rot affects answer quality and to test whether Recursive Language Models (RLMs) can address it.

An RLM, as described by Zhang et al. in their 2025 paper (arXiv:2512.24601), does not take the entire input at once. Instead, it works like a programmer running a debugger — it reads a small piece of the context, decides what to look at next, executes a retrieval command, sees the result, and repeats. This iterative approach means the model only ever processes relevant slices of the data, avoiding the attention decay that causes context rot.

While RLMs solve the core problem, they introduce a different concern. Without any control mechanism, an RLM can loop indefinitely, issue the same command repeatedly, or burn through tokens without making progress. To address this, the main contribution of this dissertation is a harness layer that wraps the RLM execution loop. The harness has three parts: an execution controller that sets hard limits on steps and tokens, a loop detector that identifies repetitive commands and breaks the cycle, and a result cache that avoids re-running commands that were already executed.

Three systems are built and compared: a vanilla LLM baseline that stuffs the full context into one prompt, an RLM using the official library from the paper's author, and a harness-controlled RLM that adds the safety and efficiency layer on top. All three systems are tested on ecommerce catalog queries, codebase questions, and documentation lookups.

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
| 1 | System Architecture Overview |
| 2 | Module Descriptions |
| 2.1 | DataSource Abstraction |
| 2.2 | LLM Backend Abstraction |
| 2.3 | System 1 — Vanilla LLM Baseline |
| 2.4 | System 2 — RLM using the Official Library |
| 2.5 | System 3 — Harness-Controlled RLM |
| 2.6 | REPL Environment |
| 2.7 | Benchmark and Evaluation Framework |
| 2.8 | RLM Server |
| 3 | How the Three Systems Process a Query |
| 4 | Technical Specifications |
| 5 | Design Decisions |
| 6 | Progress and Plan |
| 7 | Abbreviations |

---

## 1. SYSTEM ARCHITECTURE OVERVIEW

The project is built around three systems that answer the same query using different strategies. All three systems are plugged into the same data source and LLM backend through a shared interface, so the comparison is fair. The only thing that changes between systems is how they use the context.

The diagram below shows how the components are connected.

```mermaid
graph TD
    UQ([User Query])

    UQ --> S1[System 1: Vanilla LLM Baseline]
    UQ --> S2[System 2: RLM - official rlms library]
    UQ --> S3[System 3: Harness-RLM]

    S3 --> EC[ExecutionController]
    S3 --> LD[LoopDetector]
    S3 --> RC[ResultCache]

    S1 --> DS[DataSource Interface]
    S2 --> DS
    EC --> DS
    LD --> DS
    RC --> DS

    DS --> C1[CatalogSource]
    DS --> C2[CodebaseSource]
    DS --> C3[ConfluenceSource]

    S1 --> LB[LLM Backend Interface]
    S2 --> LB
    S3 --> LB

    LB --> G[GeminiBackend]
    LB --> O[OpenAIBackend]
```

The two core abstractions here are the DataSource interface and the LLM Backend interface. Having these as abstract layers means the three systems do not care whether they are querying an ecommerce catalog or a Git repository, and they do not care whether the underlying model is Gemini or GPT. Any combination works without changing the inference logic.

---

## 2. MODULE DESCRIPTIONS

### 2.1 DataSource Abstraction

The DataSource is the layer that knows about the actual data being queried. It is defined as an abstract base class so that any domain can be plugged in by implementing a fixed set of methods. The three systems use this interface to get context and execute retrieval commands.

The key methods are straightforward. One method returns the entire data as a single string, which the baseline system uses to build its mega-prompt. Another returns documentation of available commands, which the RLM uses to know what it can ask. The most important method takes a command name and a set of parameters, runs that command against the actual data, and returns the result. There is also a method that returns summary statistics about the data source — how many products, how many files, and so on.

Three data sources have been implemented so far.

The first is CatalogSource, which wraps a synthetic ecommerce product catalog with 50 products across eight categories. It supports commands for indexing, searching, reading a product by ID, filtering by category or price range, and comparing two products. This is the primary benchmark use case because it is straightforward to define right and wrong answers.

The second is CodebaseSource. It takes one or more directory paths, walks the file tree at startup, and builds an index of all files with their sizes and line counts. It supports searching by keyword, reading a specific file with optional line range, filtering by extension or directory name, and running a regex grep across all files. This use case is relevant to Flipkart's engineering context where developers query large internal codebases.

The third is ConfluenceSource. It accepts pages either as Markdown file paths on disk or as inline title-and-content dictionaries. It supports searching by keyword, reading a specific page, and filtering by tag or title. This is intended for querying internal documentation.

---

### 2.2 LLM Backend Abstraction

The LLM Backend is a thin layer that wraps the actual model API. It has four responsibilities: generate a response, count tokens in a given input, convert the internal conversation format into whatever the API expects, and expose the model ID as a string.

Two backends are implemented. The GeminiBackend uses the new google-genai SDK and defaults to the gemini-2.5-flash model. The OpenAIBackend uses the openai Python package and handles token counting through tiktoken. Both backends accept the same internal conversation format — a list of dictionaries with role and parts fields — and convert it to the API's native format before making the call.

Having this abstraction means that switching from Gemini to OpenAI for an entire benchmark run is a one-line change in the configuration file.

---

### 2.3 System 1 — Vanilla LLM Baseline

The baseline system represents how most LLM-powered tools work today. It collects the entire context from the DataSource in one call, builds a single prompt by concatenating the system instructions, the full context, and the user query, and makes one LLM call to get the answer.

The purpose of this system is not to win. It is to demonstrate what context rot looks like in practice. As the catalog or codebase grows larger, the model's ability to answer questions about information that appeared early in the prompt will measurably degrade. The baseline provides the reference point against which the other two systems are compared.

Every result from the baseline includes the number of input tokens, output tokens, total tokens, and wall-clock latency. These numbers are recorded for comparison.

---

### 2.4 System 2 — RLM using the Official Library

System 2 uses the official rlms library, which was written by Alex Zhang, the lead author of the RLM paper. Using the author's own library rather than a reimplementation is important for academic credibility — it means the comparison is against the real thing, not an approximation.

The library provides an RLM class that manages an iterative loop. At each step, the model writes Python code inside a code block tagged as repl. The library executes that code in a real Python REPL, captures the output, and feeds it back to the model. The model then writes more code based on what it saw. This continues until the model sets a special answer variable to signal that it is done.

The challenge in using this library with the DataSource abstraction is that the library expects Python-callable functions, not a structured command interface. The solution is to build a custom_tools dictionary that wraps the DataSource methods as plain Python functions. Three functions are created: one that executes a named command and returns its output, one that returns the command documentation, and one that returns summary statistics. These are passed to the RLM class and injected into the REPL namespace, so the model can call them directly from its Python code.

The full data overview from the DataSource goes into the REPL as the context variable. The user query is passed as the root_prompt parameter. From there, the library handles the loop automatically.

---

### 2.5 System 3 — Harness-Controlled RLM

System 3 is where the main contribution of the dissertation sits. It uses a custom RLM inference loop — not the official library — because the harness needs to inspect every command before it is executed. The loop asks the model to output a JSON object with a command name and parameters. The harness intercepts that JSON, checks it, and decides whether to execute it, return a cached result, or break out of a loop.

The harness has three components.

The first is the ExecutionController. This is the simplest of the three. It tracks how many steps have been taken and how many tokens have been consumed so far. Before each new step, it checks whether either limit has been reached. If it has, the loop stops and the system asks the model to produce its best answer with what it has. This prevents runaway queries that would otherwise run for dozens of steps and cost many times more than necessary.

The second is the LoopDetector. One failure mode that shows up regularly in unconstrained RLM systems is that the model gets stuck issuing the same command over and over with slightly different wording. For example, it might search for "gaming laptop" and then "best gaming laptop" and then "gaming laptop under 80000" in a cycle without ever deciding to commit to an answer. The LoopDetector catches this by computing the Jaccard similarity between the current command and each of the last few commands. Jaccard similarity is the size of the intersection of two sets of words divided by the size of their union. If the similarity is above the threshold — set at 0.90 — the command is flagged as a loop and the model receives a message telling it to try a different approach.

The third is the ResultCache. If the model asks for the same command with the same parameters more than once — which happens when the model forgets what it already retrieved — the cache catches it. The result from the first execution is stored under a key made from the command name and sorted parameters. On a repeat request, the stored result is returned immediately without making another call to the DataSource or spending any tokens on re-execution.

The diagram below shows how a query moves through System 3 at each step.

```mermaid
flowchart TD
    A([Query received]) --> B[Build system prompt from DataSource description]
    B --> C{Within step limit and token budget?}
    C -- No --> D[Ask model for final answer with available context]
    D --> Z([Return answer])
    C -- Yes --> E[LLM generates JSON command]
    E --> F{ResultCache: same command seen before?}
    F -- Cache hit --> G[Return stored result instantly]
    G --> C
    F -- Cache miss --> H{LoopDetector: Jaccard similarity above 0.90?}
    H -- Loop detected --> I[Inject loop-break instruction into conversation]
    I --> C
    H -- OK --> J[Execute command on DataSource]
    J --> K{Command is ANSWER?}
    K -- Yes --> Z
    K -- No --> L[Append result to conversation]
    L --> C
```

---

### 2.6 REPL Environment

The REPL Environment is the execution layer for System 3. When the harness decides that a command should be run, it hands the command name and parameters to the REPL Environment, which delegates to the DataSource. The result comes back as a CommandResult object with a success flag and a text output.

The REPL Environment also keeps a running trace of every step — what command was issued, what parameters were passed, a short preview of the output, whether it succeeded, and whether it came from the cache. This trace is included in the final result and is useful for understanding what happened during a complex query.

---

### 2.7 Benchmark and Evaluation Framework

The benchmark framework runs all three systems on the same set of questions and records the results in a consistent format.

Each benchmark question has an ID, a question text, a category, and a list of key terms that should appear in a correct answer. Scoring is done by counting what fraction of the key terms are present in the answer text. This gives a score between 0 and 1. It is not a perfect metric, but it is consistent, reproducible, and does not require human judges for every run.

Each question produces a result dictionary with the answer text, input tokens, output tokens, total tokens, latency in seconds, number of steps taken, and the calculated accuracy score.

Use cases are configured through YAML files stored in the usecases directory. A YAML file specifies which DataSource to use, which LLM provider and model to use, and where to find the benchmark questions. This means switching between ecommerce, codebase, and Confluence benchmarks is a matter of loading a different YAML file, not rewriting code.

Three benchmark question sets have been prepared. The ecommerce set has 20 questions covering search, price filtering, comparisons, and category queries. The codebase set has 10 questions about entry points, dependencies, configuration, and architecture. The Confluence set has 10 questions about architecture, deployment, and onboarding processes.

---

### 2.8 RLM Server

One additional component built as part of this project is an HTTP server that wraps the RLM into an API that looks exactly like the OpenAI Chat Completions API. The idea behind this is simple: any existing code that calls an LLM through the standard API should be able to switch to using an RLM just by changing the server address. No other changes are needed.

The server accepts the standard messages array with system and user roles. The system message content becomes the context payload that goes into the REPL, and the last user message becomes the query. The response is returned in exactly the same JSON format that OpenAI returns, so any client that works with OpenAI also works with this server.

Streaming is also supported. Since the RLM takes longer than a regular LLM call — it runs multiple iterations before returning — streaming lets the caller see progress notes after each iteration rather than waiting for everything to finish at once.

This server is relevant to the dissertation because it makes it possible to benchmark RLM against a vanilla LLM in any external system without writing any integration code.

---

## 3. HOW THE THREE SYSTEMS PROCESS A QUERY

To make the differences concrete, here is how each system handles the same question: "Which gaming laptops under 80,000 rupees have a dedicated GPU?"

System 1 takes all 50 products and writes them into a single prompt. It then asks the model to answer the question. The model reads through the full catalog and produces an answer. If the catalog were ten times larger, the model would still try to read everything, but it would start missing products mentioned near the beginning.

System 2 starts with the catalog overview in its context variable. On the first iteration, the model writes a short Python script that calls execute_command to search for gaming laptops. It gets back a list of matching products. On the next iteration, it calls execute_command again to filter by price. It reads the results, checks GPU specifications, and when it has enough information, it sets the answer variable. The loop stops.

System 3 follows a similar iterative pattern but with the JSON-command protocol and the harness watching every step. If the model happens to issue a search command it already ran, the cache returns the result immediately. If it starts repeating similar searches without making progress, the loop detector steps in. If it takes too many steps or spends too many tokens, the execution controller stops it and forces a conclusion.

The diagram below shows the sequence for System 3 specifically.

```mermaid
sequenceDiagram
    participant User
    participant Harness as Harness Layer
    participant LLM as LLM (Gemini)
    participant Cache as ResultCache
    participant Loop as LoopDetector
    participant DS as DataSource

    User->>Harness: Query
    Harness->>LLM: System prompt + query
    LLM-->>Harness: {"command": "SEARCH", "params": {"query": "gaming laptop"}}
    Harness->>Cache: Check cache
    Cache-->>Harness: Miss
    Harness->>Loop: Check similarity
    Loop-->>Harness: OK
    Harness->>DS: execute_command(SEARCH, ...)
    DS-->>Harness: Search results
    Harness->>LLM: Results + next turn prompt
    LLM-->>Harness: {"command": "FILTER", "params": {"max_price": 80000}}
    Harness->>Cache: Check cache
    Cache-->>Harness: Miss
    Harness->>Loop: Check similarity
    Loop-->>Harness: OK
    Harness->>DS: execute_command(FILTER, ...)
    DS-->>Harness: Filtered results
    Harness->>LLM: Results + next turn prompt
    LLM-->>Harness: {"command": "ANSWER", "params": {"text": "..."}}
    Harness-->>User: Final answer + trace + cache stats
```

---

## 4. TECHNICAL SPECIFICATIONS

| Parameter | Value |
|---|---|
| Primary LLM | Gemini 2.5 Flash |
| RLM Library | rlms (pip install rlms), Zhang et al. 2025 |
| RLM Backend in official library | GeminiClient from rlm.clients.gemini |
| Maximum iterations per query (System 2) | 10 |
| Maximum steps per query (System 3) | 10 |
| Maximum tokens per query (System 3) | 50,000 |
| Loop detection similarity threshold | 0.90 (Jaccard) |
| Result cache size | 128 entries (LRU) |
| Ecommerce catalog size | 50 products, 8 categories |
| Ecommerce benchmark questions | 20 |
| Codebase benchmark questions | 10 |
| Confluence benchmark questions | 10 |
| Accuracy metric | Keyword overlap score, range 0 to 1 |
| Use case configuration format | YAML |
| Python version | 3.12 |
| RLM Server framework | FastAPI with Uvicorn |

---

## 5. DESIGN DECISIONS

A few choices made during implementation are worth explaining, because they are not obvious from the code alone.

**Why abstract the DataSource?**
The first prototype had the RLM loop hard-coded to work with the ecommerce catalog. That meant the code assumed specific command names, specific output formats, and a specific data shape. When the requirement came up to also benchmark on a codebase and on Confluence pages, the only clean way to handle it was to define a formal interface. Now all three systems are written against the interface, not against any specific domain. Adding a new use case means writing a new class that implements the interface — nothing else changes.

**Why use the official rlms library for System 2?**
There was a choice between re-implementing the RLM loop from the paper and using the author's own library. Using the official library is better from a research standpoint because it removes any argument that the RLM comparison was implemented incorrectly. If the baseline outperforms the RLM, no one can say it is because the RLM was implemented badly. The library is also actively maintained and supports Gemini natively.

**Why keep a separate custom loop for System 3?**
The official library runs Python code inside a REPL. The harness needs to see the command before it is executed, check it against the cache and the loop detector, and potentially stop it. The library does not expose that kind of hook at the per-command level. A custom JSON-command loop was therefore written for System 3, where the harness has complete control over every step.

**Why Jaccard similarity for loop detection?**
The simpler approach would be to check for exact command duplicates. But the model rarely issues exactly the same command twice. It usually varies the wording slightly — "gaming laptop" becomes "laptop with GPU" — which is still semantically a loop. Jaccard similarity over word sets catches these near-duplicates without needing an LLM call to judge similarity. It is fast, deterministic, and has no token cost.

**Why an LRU cache rather than a persistent store?**
Within a single query, there is no need for a database. The LRU cache lives in memory, is keyed on the command name and parameters, and is reset between queries. This keeps things simple. If cross-query caching becomes useful in future experiments, it can be added as an extension without changing the harness structure.

**Why build an OpenAI-compatible server?**
The server makes it possible to plug the RLM into any existing system that already calls an LLM. Rather than writing adapters for each integration, anyone using the OpenAI API format can point their client at this server instead. For the dissertation, this is useful because it allows benchmarking RLM in realistic settings without modifying the system being tested.

---

## 6. PROGRESS AND PLAN

### 6.1 What Has Been Done

As of 21 June 2026, the following components are complete and working end to end.

The DataSource abstraction and all three implementations (CatalogSource, CodebaseSource, ConfluenceSource) are done. The LLM Backend abstraction with Gemini and OpenAI backends is done. All three inference systems are implemented. The harness layer with the ExecutionController, LoopDetector, and ResultCache is done and integrated into System 3. The REPL environment for System 3 is working. The benchmark runner that compares all three systems on any use case is done. The YAML configuration loader for switching use cases is done. The benchmark question sets for all three use cases are ready. The OpenAI-compatible RLM server is done and tested.

### 6.2 Remaining Plan

| Phase | Start Date | End Date | Work | Status |
|---|---|---|---|---|
| Phase 1: Literature Review | 25 Apr 2026 | 08 May 2026 | Study context rot, RLM paper, agentic system survey | Completed |
| Phase 2: Baseline Development | 09 May 2026 | 22 May 2026 | Vanilla LLM system, data pipeline, initial benchmarks | Completed |
| Phase 3: RLM Implementation | 23 May 2026 | 12 Jun 2026 | Custom RLM loop, official library integration, multi-use-case architecture | Completed |
| Phase 4: Harness Development | 13 Jun 2026 | 03 Jul 2026 | ExecutionController, LoopDetector, ResultCache, integration into System 3 | In Progress |
| Phase 5: Integration and Testing | 04 Jul 2026 | 17 Jul 2026 | End-to-end testing across all three systems and all three use cases | Pending |
| Phase 6: Experimentation | 18 Jul 2026 | 31 Jul 2026 | Full benchmark runs, result analysis, ablation studies on harness parameters | Pending |
| Phase 7: Documentation | 01 Aug 2026 | 14 Aug 2026 | Final dissertation report, references, submission | Pending |

---

## 7. ABBREVIATIONS

| Abbreviation | Full Form |
|---|---|
| ABC | Abstract Base Class |
| AI | Artificial Intelligence |
| API | Application Programming Interface |
| BITS | Birla Institute of Technology and Science |
| GPU | Graphics Processing Unit |
| HTTP | Hypertext Transfer Protocol |
| JSON | JavaScript Object Notation |
| LLM | Large Language Model |
| LRU | Least Recently Used |
| ML | Machine Learning |
| MTech | Master of Technology |
| NLP | Natural Language Processing |
| Q and A | Question and Answering |
| RAG | Retrieval-Augmented Generation |
| REPL | Read-Eval-Print Loop |
| RLM | Recursive Language Model |
| RoPE | Rotary Positional Embedding |
| SDK | Software Development Kit |
| SSE | Server-Sent Events |
| WILP | Work Integrated Learning Programmes |
| YAML | YAML Ain't Markup Language |
