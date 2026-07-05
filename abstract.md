Here is the complete, formatted Markdown version of the document, structured cleanly with appropriate headers, tables, and lists for easy copying.

---

# DISSERTATION OUTLINE REPORT

**Course No.:** AIMLCZG628T

**Course Title:** Dissertation

**Research Area:** Artificial Intelligence / Large Language Models / Agentic AI Systems / Recursive Language Model (RLM)

**Academic Year:** Second Semester of Academic Year 2025-2026

**Institution:** Work Integrated Learning Programmes (WILP) Division, Birla Institute of Technology & Science (BITS), Pilani

---

## Cover Page Information

* **Dissertation / Project Title:** Recursive Language Models (RLM) to Mitigate Context Rot in AI Agents: A Harness-Based Approach
* **Student Name:** Devasish Ghosh
* **BITS ID:** 2024AA05609
* **Degree:** MTech in AI & ML
* **Student Email Address:** dev.achieve@gmail.com
* **Employing Organization & Location:** Flipkart Internet Pvt Ltd., Tower 5A, 5B, 5C, Embassy Tech Village Rd, Devarabisanahalli, Bellandur, Bengaluru, Karnataka 560103, India
* **Project Work Carried Out At:** Flipkart, Bengaluru
* **Date:** May, 2026

---

## Contents

| Section | Page |
| --- | --- |
| 1. Broad Area of Work | 3 |
| 2. Background | 3 |
| 3. Objectives | 3 |
| 4. Scope of Work | 4 |
| 5. Plan of Work | 4 |
| 6. Literature References | 5 |
| 7. Particulars of the Supervisor and Examiner | 6 |
| 8. Remarks of the Supervisor | 6 |

---

## 1. Broad Area of Work

This project falls under the broad domain of Artificial Intelligence, with a specific focus on:

* Natural Language Processing (NLP)
* Large Language Models (LLMs)
* Agentic AI Systems
* Long-context reasoning and retrieval
* System design for scalable AI architectures

The work specifically explores recursive reasoning systems and execution control mechanisms to improve the performance of AI agents handling large and complex inputs.

---

## 2. Background

Large Language Models (LLMs) have become the backbone of modern AI systems, especially in conversational agents, retrieval-augmented generation (RAG), and autonomous agents.

However, these systems face a critical limitation known as **Context Rot**. Context rot refers to the degradation in model performance as the input context grows longer. This leads to:

* Loss of relevant information
* Increased hallucination
* Inefficient reasoning
* Higher computational cost

These challenges are especially visible in production-scale AI systems where long-context processing is common.

Recent research introduces **Recursive Language Models (RLMs)**, which process input prompts programmatically using a structured execution loop using a Read-Eval-Print Loop (REPL) mechanism. Instead of consuming the entire context at once, RLMs iteratively analyze and process smaller portions of the input, thereby reducing cognitive overload.

However, RLMs lack global execution control, which can result in:

* Inefficient recursion
* Redundant processing
* Unstable outputs

To address this, the concept of **Harness Engineering** is introduced. A harness acts as a control and orchestration layer that governs the execution of RLMs, improving efficiency, stability, and performance. This project aims to combine RLM and Harness Engineering to systematically mitigate context rot in AI agents.

---

## 3. Objectives

The primary objectives of this project are:

* To understand and analyze the problem of context rot in long-context AI systems.
* To study and implement Recursive Language Models (RLMs) for structured reasoning.
* To design and develop a Harness Layer for controlling RLM execution.
* To integrate RLM and the harness into a unified system for AI agents.
* To evaluate the performance of:
* Traditional LLM systems
* RLM-based systems
* Harness-guided RLM systems


* To demonstrate improvements in:
* Accuracy
* Efficiency
* Stability
* Cost (token usage)



---

## 4. Scope of Work

The scope of this dissertation includes:

* Implementation of a baseline LLM-based system for long-context tasks.
* Integration of an RLM runtime using existing libraries or a custom implementation.
* Design and development of a Harness Layer, including:
* Execution control
* Loop detection
* Memory/caching mechanisms
* Strategy guidance


* Experimental evaluation using tasks such as:
* Long document summarization
* Question answering over large contexts
* Multi-step reasoning


* Comparative analysis of different system architectures.

The work will focus on system design, experimentation, and evaluation, rather than developing new foundation models.

---

## 5. Plan of Work

| Phase | Timeline (Weeks) | Dates | Work to be Done |
| --- | --- | --- | --- |
| **Phase 1: Literature Review** | Week 1-2 | 25 Apr 2026 - 08 May 2026 | Study context rot, RLM, and agentic systems |
| **Phase 2: Baseline Development** | Week 3-4 | 09 May 2026 - 22 May 2026 | Build and evaluate standard LLM system |
| **Phase 3: RLM Implementation** | Week 5-7 | 23 May 2026 - 12 Jun 2026 | Integrate and test RLM-based execution |
| **Phase 4: Harness Development** | Week 8-10 | 13 Jun 2026 - 03 Jul 2026 | Design control layer (core contribution) |
| **Phase 5: Integration** | Week 11-12 | 04 Jul 2026 - 17 Jul 2026 | Combine RLM + Harness |
| **Phase 6: Experimentation** | Week 13-14 | 18 Jul 2026 - 31 Jul 2026 | Run benchmarks and collect results |
| **Phase 7: Documentation** | Week 15-16 | 01 Aug 2026 - 14 Aug 2026 | Final report, analysis, and submission |

---

## 6. Literature References

1. **Zhang, A. et al.** *Recursive Language Models* (2025)
2. **RLM** Official Repository
3. **RLM** PyPI Package
4. **LangChain** - Framework for LLM-based applications
5. **LangGraph** - Graph-based agent orchestration
6. **Lewis, P. et al.** *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*
7. **OpenAI.** *GPT Models and Long Context Limitations*
8. **Sutton & Barto.** *Reinforcement Learning: An Introduction* (for iterative decision processes)

---

## 7. Particulars of the Supervisor and Examiner

| Particulars | Supervisor | Additional Examiner |
| --- | --- | --- |
| **Name** | Saovik Singh | Archan Pratap Mishra |
| **Qualification** | B.Tech | M.Tech (IIIT-B) |
| **Designation** | Director - Engineering | Senior Architect |
| **Employing Organization & Location** | Flipkart Internet Pvt Ltd., Tower 5A, 5B, 5C, Embassy Tech Village Rd, Devarabisanahalli, Bellandur, Bengaluru, Karnataka 560103, India | Flipkart Internet Pvt Ltd., Tower 5A, 5B, 5C, Embassy Tech Village Rd, Devarabisanahalli, Bellandur, Bengaluru, Karnataka 560103, India |
| **Phone No.** | 9945189696 | 9980645602 |
| **Email Address** | saovik.singh@flipkart.com | archan.mishra@flipkart.com |

---

## 8. Remarks of the Supervisor

"I have worked closely with the student in our engineering team and have seen strong skills in system design and problem-solving.

The problem chosen in this project—performance issues in long-context LLM systems (context rot)—is something we are actively facing in real-world systems. As we scale AI agents and LLM-based workflows in our organization, we see clear challenges with large inputs. These include higher cost, latency, and inconsistent outputs. The student has correctly identified this gap and proposed a practical approach.

Using Recursive Language Models (RLMs) is a good step toward handling long context in a structured way. More importantly, adding a harness layer shows strong engineering thinking. This layer helps in controlling execution, avoiding inefficiencies, and making the system more reliable.

The overall approach is well thought out. The plan to compare LLM, RLM, and harness-based RLM systems is practical and aligned with how we evaluate solutions in industry. Based on my experience working with the student, I am confident in their ability to complete this work successfully. The outcomes of this project can be useful for building more reliable and scalable AI systems.

I approve this project and recommend proceeding with the implementation."

**Supervisor's Name:** Saovik Singh

**Employing Organization:** Flipkart Internet Pvt Ltd.

---

## Signatures

```text
Student Signature: D.Ghosh
Name: Devasish Ghosh

Supervisor Signature: [Signed]
Name: Saovik Singh

Additional Examiner Signature: [Signed]
Name: Archan Pratap Singh

```