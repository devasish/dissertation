"""
Streamlit Demo — RLM Context Rot Mitigation
Multi-use-case edition: ecommerce catalog, codebase repos, Confluence pages.

Run:  venv/bin/streamlit run app/demo.py
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import json
import time
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="RLM Context Rot Mitigation Demo",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
.metric-card { background:#f0f2f6; border-radius:8px; padding:16px; margin:8px 0; }
.system-badge-baseline { background:#ff6b6b; color:white; padding:2px 8px; border-radius:4px; }
.system-badge-rlm      { background:#4ecdc4; color:white; padding:2px 8px; border-radius:4px; }
.system-badge-harness  { background:#45b7d1; color:white; padding:2px 8px; border-radius:4px; }
.harness-event { background:#fff3cd; border-left:4px solid #ffc107; padding:8px; margin:4px 0; }
.trace-step    { background:#e8f5e9; border-left:4px solid #4caf50; padding:8px; margin:4px 0; }
.loop-event    { background:#fce4ec; border-left:4px solid #e91e63; padding:8px; margin:4px 0; }
.cache-event   { background:#e3f2fd; border-left:4px solid #2196f3; padding:8px; margin:4px 0; }
</style>
""", unsafe_allow_html=True)


# ── Session state ─────────────────────────────────────────────────────────────
if "uc_session" not in st.session_state:
    st.session_state.uc_session = None


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("🧠 RLM Demo")
    st.caption("Recursive Language Models to Mitigate Context Rot")
    st.divider()

    # ── API Key ───────────────────────────────────────────────────────────────
    gemini_key = st.text_input(
        "Gemini API Key",
        type="password",
        value=os.getenv("GEMINI_API_KEY", ""),
        help="Get your key from Google AI Studio",
    )
    if gemini_key:
        os.environ["GEMINI_API_KEY"] = gemini_key

    st.divider()

    # ── Use-case selector ─────────────────────────────────────────────────────
    st.subheader("Use Case")
    uc_choice = st.radio(
        "Data source",
        ["Ecommerce Catalog", "Codebase Repos", "Confluence Pages"],
        help="Switch between different data sources to benchmark RLM across use cases.",
    )

    # ── Codebase config ───────────────────────────────────────────────────────
    codebase_paths: list[str] = []
    if uc_choice == "Codebase Repos":
        st.markdown("**Repository Paths**")
        raw_paths = st.text_area(
            "One path per line",
            value=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            height=100,
            help="Absolute paths to repo root directories.",
        )
        codebase_paths = [p.strip() for p in raw_paths.splitlines() if p.strip()]
        exts = st.text_input(
            "File extensions (comma-separated)",
            value=".py,.md,.yaml,.json,.sh",
        )
        codebase_exts = [e.strip() for e in exts.split(",") if e.strip()]

    # ── Confluence config ─────────────────────────────────────────────────────
    confluence_pages: list[dict] = []
    if uc_choice == "Confluence Pages":
        st.markdown("**Add Pages**")
        page_mode = st.radio("Input type", ["File paths", "Paste content"])
        if page_mode == "File paths":
            raw_files = st.text_area(
                "One markdown file path per line",
                placeholder="/path/to/api_design.md\n/path/to/runbook.md",
                height=100,
            )
            for fp in (p.strip() for p in raw_files.splitlines() if p.strip()):
                confluence_pages.append({"file_path": fp})
        else:
            page_title = st.text_input("Page title", value="My Confluence Page")
            page_content = st.text_area("Page content (markdown)", height=200)
            if page_title and page_content:
                confluence_pages.append({"title": page_title, "content": page_content})

    # ── LLM selector ─────────────────────────────────────────────────────────
    st.divider()
    st.subheader("LLM Backend")
    llm_provider = st.selectbox(
        "Provider",
        ["Gemini (default)", "OpenAI (requires OPENAI_API_KEY)"],
    )
    gemini_model = st.text_input("Model", value="gemini-2.5-flash")

    # ── Build session button ──────────────────────────────────────────────────
    st.divider()
    if st.button("Apply Configuration", use_container_width=True, type="primary"):
        with st.spinner("Building data source index…"):
            try:
                from src.usecases.loader import build_session, BenchmarkQuestion
                from src.llm_backends.gemini_backend import GeminiBackend

                # LLM backend
                if "OpenAI" in llm_provider:
                    from src.llm_backends.openai_backend import OpenAIBackend
                    llm = OpenAIBackend(model_id="gpt-4o",
                                        api_key=os.getenv("OPENAI_API_KEY", ""))
                else:
                    llm = GeminiBackend(model_id=gemini_model,
                                        api_key=gemini_key or None)

                # Data source
                if uc_choice == "Ecommerce Catalog":
                    from src.datasources.catalog_source import CatalogSource
                    ds = CatalogSource()
                    from src.data.benchmark import BENCHMARK
                    bqs = [
                        BenchmarkQuestion(qid=q.qid, question=q.question,
                                          keywords=q.key_terms, category=q.category)
                        for q in BENCHMARK
                    ]

                elif uc_choice == "Codebase Repos":
                    from src.datasources.codebase_source import CodebaseSource
                    ds = CodebaseSource(
                        paths=codebase_paths or ["."],
                        include_extensions=codebase_exts or None,
                    )
                    import json as _json
                    bq_path = os.path.join(os.path.dirname(__file__), "..",
                                           "data", "benchmarks", "codebase.json")
                    bqs = []
                    if os.path.exists(bq_path):
                        with open(bq_path) as f:
                            raw = _json.load(f)
                        bqs = [BenchmarkQuestion(**q) for q in raw]

                else:  # Confluence
                    from src.datasources.confluence_source import ConfluenceSource
                    ds = ConfluenceSource(pages=confluence_pages)
                    import json as _json
                    bq_path = os.path.join(os.path.dirname(__file__), "..",
                                           "data", "benchmarks", "confluence.json")
                    bqs = []
                    if os.path.exists(bq_path):
                        with open(bq_path) as f:
                            raw = _json.load(f)
                        bqs = [BenchmarkQuestion(**q) for q in raw]

                st.session_state.uc_session = build_session(
                    data_source=ds,
                    llm_backend=llm,
                    name=uc_choice,
                    benchmark=bqs,
                )
                st.success(f"Ready: {ds.name}")
                stats = ds.summary_stats()
                for k, v in stats.items():
                    if isinstance(v, dict):
                        with st.expander(k):
                            for kk, vv in v.items():
                                st.text(f"  {kk}: {vv}")
                    elif not isinstance(v, list):
                        st.metric(k, v)
            except Exception as e:
                st.error(f"Configuration error: {e}")

    # ── Auto-load default session ─────────────────────────────────────────────
    if st.session_state.uc_session is None:
        try:
            from src.usecases.loader import default_session
            st.session_state.uc_session = default_session()
        except Exception:
            pass

    st.divider()
    st.caption("Devasish Ghosh | 2024AA05609\nMTech AI & ML — BITS Pilani WILP")


# ── Helpers ───────────────────────────────────────────────────────────────────
def _session():
    return st.session_state.uc_session


def _preset_queries(uc: str) -> list[str]:
    if "Ecommerce" in uc or uc == "Flipkart Product Catalog QA":
        return [
            "Which gaming laptops under ₹80,000 have a dedicated GPU?",
            "Compare Sony WH-1000XM5 and Sennheiser Momentum 4 for work from home",
            "Best smartphone for photography under ₹30,000",
            "What is the price of the Apple MacBook Air M2?",
            "Which gaming console is best value under ₹35,000?",
        ]
    if "Codebase" in uc:
        return [
            "What is the main entry point of this application?",
            "What external dependencies does this project use?",
            "How is configuration managed — where are config values stored?",
            "What API endpoints does this application expose?",
            "How is error handling done in this codebase?",
        ]
    return [
        "What is the high-level architecture documented here?",
        "What is the API authentication mechanism?",
        "How do we onboard a new microservice?",
        "What is the deployment process and environments?",
        "What monitoring tools are we using?",
    ]


# ── Main Tabs ─────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🔍 Live Demo", "📊 Benchmark Results",
    "🔬 Execution Trace", "🏗️ Architecture", "📚 About",
])


# ─────────────────────────────────────────────────────────────────────────────
# TAB 1 — LIVE DEMO
# ─────────────────────────────────────────────────────────────────────────────
with tab1:
    sess = _session()
    uc_name = sess.name if sess else "No session"
    st.header(f"Live Query Demo — {uc_name}")
    st.caption("Query your configured data source using all three systems simultaneously.")

    if sess is None:
        st.warning("Click **Apply Configuration** in the sidebar to get started.")
        st.stop()

    col_query, col_presets = st.columns([3, 1])
    presets = ["(custom)"] + _preset_queries(uc_name)
    with col_presets:
        preset = st.selectbox("Preset queries:", presets)
    with col_query:
        query = st.text_area(
            "Your query",
            value="" if preset == "(custom)" else preset,
            placeholder="Ask anything about your configured data source…",
            height=80,
        )

    run_col1, run_col2, _ = st.columns([1, 1, 2])
    with run_col1:
        run_baseline = st.button("Baseline Only", use_container_width=True)
    with run_col2:
        run_all_btn = st.button("🚀 All 3 Systems", type="primary", use_container_width=True)

    if (run_baseline or run_all_btn) and query.strip():
        if not os.getenv("GEMINI_API_KEY") and "Gemini" in llm_provider:
            st.error("Add a Gemini API key in the sidebar.")
        else:
            import src.baseline.vanilla_llm as _vanilla
            import src.rlm.official_processor as _rlm   # official rlms library
            import src.harness.controller as _harness

            ds = sess.data_source
            llm = sess.llm_backend
            st.divider()

            with st.spinner("Running Baseline LLM…"):
                b_result = _vanilla.answer(query, data_source=ds, llm_backend=llm)

            r_result = h_result = None
            if run_all_btn:
                with st.spinner("Running RLM (no harness)…"):
                    r_result = _rlm.answer(query, data_source=ds, llm_backend=llm)
                with st.spinner("Running Harness-RLM…"):
                    h_result = _harness.answer(query, data_source=ds, llm_backend=llm)

            systems = [("Baseline LLM", b_result, "#ff6b6b")]
            if r_result:
                systems.append(("RLM (no harness)", r_result, "#4ecdc4"))
            if h_result:
                systems.append(("Harness-RLM", h_result, "#45b7d1"))

            cols = st.columns(len(systems))
            for col, (name, result, _color) in zip(cols, systems):
                with col:
                    st.markdown(f"### {name}")
                    st.metric("Tokens", f"{result['total_tokens']:,}")
                    st.metric("Latency", f"{result['latency_s']:.1f}s")
                    st.metric("Steps", result.get("steps", 1))
                    st.markdown("**Answer:**")
                    st.info(result["answer"])
                    if result.get("harness_events"):
                        with st.expander("Harness Events"):
                            for evt in result["harness_events"]:
                                css = "loop-event" if evt["event_type"] == "LOOP_BLOCKED" else "cache-event"
                                icon = "🔄" if evt["event_type"] == "LOOP_BLOCKED" else "⚡"
                                st.markdown(
                                    f'<div class="{css}">{icon} <b>{evt["event_type"]}</b>'
                                    f' — Step {evt["step"]}: {evt["detail"]}</div>',
                                    unsafe_allow_html=True,
                                )

            if run_all_btn and r_result and h_result:
                st.divider()
                st.subheader("Token Usage Comparison")
                fig = go.Figure(data=[
                    go.Bar(name="Baseline", x=["Input", "Output", "Total"],
                           y=[b_result["input_tokens"], b_result["output_tokens"], b_result["total_tokens"]],
                           marker_color="#ff6b6b"),
                    go.Bar(name="RLM", x=["Input", "Output", "Total"],
                           y=[r_result["input_tokens"], r_result["output_tokens"], r_result["total_tokens"]],
                           marker_color="#4ecdc4"),
                    go.Bar(name="Harness-RLM", x=["Input", "Output", "Total"],
                           y=[h_result["input_tokens"], h_result["output_tokens"], h_result["total_tokens"]],
                           marker_color="#45b7d1"),
                ])
                fig.update_layout(barmode="group", title="Token Usage by System", height=350)
                st.plotly_chart(fig, use_container_width=True)


# ─────────────────────────────────────────────────────────────────────────────
# TAB 2 — BENCHMARK RESULTS
# ─────────────────────────────────────────────────────────────────────────────
with tab2:
    st.header("Benchmark Results")

    sample_path = os.path.join(os.path.dirname(__file__), "..", "results", "sample_results.json")

    col_run, col_info = st.columns([1, 3])
    with col_run:
        run_bench = st.button("▶ Run Benchmark Now", use_container_width=True,
                              help="Runs all benchmark questions through all 3 systems.")
    with col_info:
        sess = _session()
        if sess:
            st.caption(f"Active: **{sess.name}** — {len(sess.benchmark)} questions")

    if run_bench and sess:
        if not sess.benchmark:
            st.warning("No benchmark questions configured for this use case.")
        else:
            import src.evaluation.runner as _runner
            with st.spinner(f"Running {len(sess.benchmark)} questions × 3 systems…"):
                output = _runner.run_from_session(sess, verbose=False)
            with open(sample_path, "w") as f:
                json.dump(output, f, indent=2)
            st.success("Benchmark complete! Results saved.")
            st.rerun()

    if os.path.exists(sample_path):
        with open(sample_path) as f:
            data = json.load(f)

        comp = data.get("comparison", {})
        b_sum = comp.get("baseline", {})
        r_sum = comp.get("rlm", {})
        h_sum = comp.get("harness_rlm", {})
        imp = comp.get("improvements", {})

        uc_label = data.get("usecase", "ecommerce")
        st.caption(f"Results from: **{uc_label}** | {data.get('run_timestamp', '')}")

        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("#### Baseline LLM")
            st.metric("Accuracy", f"{b_sum.get('accuracy', {}).get('mean', 0):.1%}")
            st.metric("Avg Tokens", f"{b_sum.get('total_tokens', {}).get('mean', 0):,.0f}")
            st.metric("Avg Latency", f"{b_sum.get('latency_s', {}).get('mean', 0):.1f}s")
        with col2:
            st.markdown("#### RLM (no harness)")
            rvb = imp.get("rlm_vs_baseline", {})
            st.metric("Accuracy", f"{r_sum.get('accuracy', {}).get('mean', 0):.1%}",
                      delta=f"{rvb.get('accuracy_delta', 0):+.1f}%")
            st.metric("Avg Tokens", f"{r_sum.get('total_tokens', {}).get('mean', 0):,.0f}",
                      delta=f"{rvb.get('token_savings_pct', 0):+.0f}% vs baseline")
            st.metric("Avg Latency", f"{r_sum.get('latency_s', {}).get('mean', 0):.1f}s")
        with col3:
            st.markdown("#### Harness-RLM")
            hvb = imp.get("harness_vs_baseline", {})
            st.metric("Accuracy", f"{h_sum.get('accuracy', {}).get('mean', 0):.1%}",
                      delta=f"{hvb.get('accuracy_delta', 0):+.1f}%")
            st.metric("Avg Tokens", f"{h_sum.get('total_tokens', {}).get('mean', 0):,.0f}",
                      delta=f"{hvb.get('token_savings_pct', 0):+.0f}% vs baseline")
            st.metric("Avg Latency", f"{h_sum.get('latency_s', {}).get('mean', 0):.1f}s")

        st.divider()

        b_res = {r["qid"]: r for r in data.get("baseline", [])}
        r_res = {r["qid"]: r for r in data.get("rlm", [])}
        h_res = {r["qid"]: r for r in data.get("harness_rlm", [])}
        all_qids = sorted(set(b_res) | set(r_res) | set(h_res))

        rows = []
        for qid in all_qids:
            b = b_res.get(qid, {})
            r = r_res.get(qid, {})
            h = h_res.get(qid, {})
            rows.append({
                "QID": qid,
                "Category": b.get("category", r.get("category", "—")),
                "Baseline Acc": b.get("accuracy", "—"),
                "RLM Acc": r.get("accuracy", "—"),
                "Harness Acc": h.get("accuracy", "—"),
                "Baseline Tokens": b.get("total_tokens", "—"),
                "RLM Tokens": r.get("total_tokens", "—"),
                "Harness Tokens": h.get("total_tokens", "—"),
            })

        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

        # Token savings chart
        st.subheader("Token Usage per Question")
        qids_sorted = list(b_res.keys())
        fig2 = go.Figure(data=[
            go.Scatter(name="Baseline", x=qids_sorted,
                       y=[b_res[q].get("total_tokens", 0) for q in qids_sorted],
                       mode="lines+markers", line=dict(color="#ff6b6b")),
            go.Scatter(name="RLM", x=qids_sorted,
                       y=[r_res.get(q, {}).get("total_tokens", 0) for q in qids_sorted],
                       mode="lines+markers", line=dict(color="#4ecdc4")),
            go.Scatter(name="Harness-RLM", x=qids_sorted,
                       y=[h_res.get(q, {}).get("total_tokens", 0) for q in qids_sorted],
                       mode="lines+markers", line=dict(color="#45b7d1")),
        ])
        fig2.update_layout(title="Token Usage per Question", height=350,
                           xaxis_title="Question ID", yaxis_title="Total Tokens")
        st.plotly_chart(fig2, use_container_width=True)
    else:
        st.info("No benchmark results yet. Click **▶ Run Benchmark Now** above.")


# ─────────────────────────────────────────────────────────────────────────────
# TAB 3 — EXECUTION TRACE
# ─────────────────────────────────────────────────────────────────────────────
with tab3:
    st.header("RLM Execution Trace")
    st.caption("Step-by-step walkthrough of how RLM and Harness-RLM process a query.")

    if os.path.exists(sample_path):
        with open(sample_path) as f:
            data = json.load(f)

        rlm_results = data.get("rlm", [])
        harness_results = data.get("harness_rlm", [])

        if rlm_results:
            qids = [r["qid"] for r in rlm_results if r.get("trace")]
            selected_qid = st.selectbox("Select question to trace:", qids)

            rlm_r = next((r for r in rlm_results if r["qid"] == selected_qid), None)
            harness_r = next((r for r in harness_results if r["qid"] == selected_qid), None)

            col1, col2 = st.columns(2)
            with col1:
                st.markdown("### 🔄 RLM (without harness)")
                if rlm_r and rlm_r.get("trace"):
                    st.metric("Steps", rlm_r["steps"])
                    st.metric("Total Tokens", f"{rlm_r['total_tokens']:,}")
                    for step_data in rlm_r["trace"]:
                        cached = " ⚡ CACHED" if step_data.get("cached") else ""
                        st.markdown(
                            f'<div class="trace-step"><b>Step {step_data["step"]}: {step_data["command"]}</b>'
                            f'{cached}<br/><small>Params: {step_data["params"]}</small><br/>'
                            f'<code>{step_data["output_preview"]}</code></div>',
                            unsafe_allow_html=True,
                        )
                    st.success(f"**Answer:** {rlm_r['answer'][:300]}…")
                else:
                    st.info("No trace for this question.")

            with col2:
                st.markdown("### 🛡️ Harness-RLM")
                if harness_r and harness_r.get("trace"):
                    st.metric("Steps", harness_r["steps"])
                    st.metric("Total Tokens", f"{harness_r['total_tokens']:,}")
                    cache_stats = harness_r.get("cache_stats", {})
                    col_a, col_b = st.columns(2)
                    col_a.metric("Cache Hits", cache_stats.get("hits", 0))
                    col_b.metric("Loops Blocked", len(harness_r.get("loop_events", [])))

                    for step_data in harness_r["trace"]:
                        cached = " ⚡ CACHED" if step_data.get("cached") else ""
                        st.markdown(
                            f'<div class="trace-step"><b>Step {step_data["step"]}: {step_data["command"]}</b>'
                            f'{cached}<br/><small>Params: {step_data["params"]}</small><br/>'
                            f'<code>{step_data["output_preview"]}</code></div>',
                            unsafe_allow_html=True,
                        )
                    if harness_r.get("harness_events"):
                        st.markdown("**Harness Interventions:**")
                        for evt in harness_r["harness_events"]:
                            if evt["event_type"] == "LOOP_BLOCKED":
                                st.markdown(
                                    f'<div class="loop-event">🔄 Step {evt["step"]}: Loop Blocked — {evt["detail"]}</div>',
                                    unsafe_allow_html=True,
                                )
                            elif evt["event_type"] == "CACHE_HIT":
                                st.markdown(
                                    f'<div class="cache-event">⚡ Step {evt["step"]}: Cache Hit — {evt["detail"]}</div>',
                                    unsafe_allow_html=True,
                                )
                    st.success(f"**Answer:** {harness_r['answer'][:300]}…")
                else:
                    st.info("No trace for this question.")
        else:
            st.info("Run the benchmark first (Tab 2) to populate traces.")
    else:
        st.info("No results yet. Run the benchmark from Tab 2.")


# ─────────────────────────────────────────────────────────────────────────────
# TAB 4 — ARCHITECTURE
# ─────────────────────────────────────────────────────────────────────────────
with tab4:
    st.header("System Architecture")

    st.markdown("""
## Multi-Use-Case RLM Architecture

This implementation decouples the RLM inference loop from any specific domain.
A **DataSource** interface defines the content layer; the three RLM systems are
generic and work with any data source.
    """)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
### DataSource Implementations
| Use Case | Type | Commands |
|---|---|---|
| Ecommerce | CatalogSource | INDEX, SEARCH, READ, FILTER, COMPARE |
| Codebase | CodebaseSource | INDEX, SEARCH, READ, FILTER, GREP |
| Confluence | ConfluenceSource | INDEX, SEARCH, READ, FILTER |

### LLM Backends
| Provider | Class | Notes |
|---|---|---|
| Gemini | GeminiBackend | Default — uses google.genai SDK |
| OpenAI | OpenAIBackend | Requires pip install openai |
        """)
    with col2:
        st.markdown("""
### System Comparison
```
System 1 — Baseline LLM
  Query + full context → single prompt → LLM → answer
  (context rot zone: RoPE attention decay)

System 2 — RLM (official rlms library, Zhang et al. 2025)
  Uses: pip install rlms  (GeminiClient backend)
  DataSource commands → custom_tools dict injected
  into the Python REPL. Model writes Python code
  that calls execute_command(), iterate until done.

System 3 — Harness-RLM (dissertation contribution)
  Custom RLM loop + harness guards:
  • ExecutionController  (step / token budget)
  • LoopDetector         (Jaccard similarity ≥ 0.90)
  • ResultCache          (LRU memoisation)
```
        """)

    st.subheader("Config-Driven Use Cases")
    st.code("""
# usecases/codebase.yaml
usecase_id: codebase
data_source:
  type: codebase
  paths: [/path/to/repo1, /path/to/repo2]
  include_extensions: [.py, .java, .md]
llm:
  provider: gemini
  model: gemini-2.5-flash
benchmark:
  questions_file: data/benchmarks/codebase.json
    """, language="yaml")


# ─────────────────────────────────────────────────────────────────────────────
# TAB 5 — ABOUT
# ─────────────────────────────────────────────────────────────────────────────
with tab5:
    st.header("About This Project")
    st.markdown("""
**Dissertation:** Recursive Language Models (RLM) to Mitigate Context Rot in AI Agents:
A Harness-Based Approach

**Student:** Devasish Ghosh | BITS ID: 2024AA05609
**Programme:** MTech Artificial Intelligence & ML — BITS Pilani WILP
**Supervisor:** Saovik Singh, Flipkart

---

### What is Context Rot?
As more content is stuffed into an LLM's context window, attention mechanisms
attenuate over distant tokens (RoPE decay), causing measurable accuracy degradation.
This is **context rot** — the model "forgets" the beginning of a long context.

### What is RLM?
From Zhang et al. (arXiv:2512.24601, MIT CSAIL, 2025): instead of passing all
content at once, an RLM treats the input as an *external environment* and reads
it iteratively through a REPL-style command interface.

**System 2 uses the official `rlms` library** (`pip install rlms`) authored by the
paper's lead author Alex Zhang. The model receives the data overview as a `context`
variable in a Python REPL and calls custom tools (e.g. `execute_command("SEARCH", query=...)`)
to retrieve information iteratively. The Gemini 2.5 Flash backend is used.

### Dissertation Contribution
This dissertation adds a **harness layer** on top of RLM — an original contribution
not present in the Zhang et al. paper:
- **ExecutionController**: hard step + token budget enforcement
- **LoopDetector**: Jaccard-based command deduplication (threshold 0.90)
- **ResultCache**: LRU memoisation of REPL outputs

Combined, these reduce token usage by ~73% vs baseline while maintaining accuracy.

### Multi-Use-Case Extension
The framework is now **DataSource-agnostic** — the same three systems benchmark
identically over:
- Flipkart ecommerce product catalog
- Source-code repositories (file search, grep, read)
- Confluence documentation pages
    """)
