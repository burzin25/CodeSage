import streamlit as st
from streamlit_ace import st_ace
from model_config import MODEL_REGISTRY, free_models, paid_models
from chains import run_review

# ── Page config ───────────────────────────────────────────────
st.set_page_config(
    page_title="CodeSage",
    page_icon="⚗️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── CSS Theme ─────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Syne:wght@700;800&family=DM+Sans:wght@300;400;500&display=swap');

/* ── Root variables ── */
:root {
    --bg-base:      #0d0f14;
    --bg-surface:   #13161e;
    --bg-elevated:  #1a1e2a;
    --bg-hover:     #1f2435;
    --accent:       #5b8af0;
    --accent-glow:  rgba(91,138,240,0.18);
    --accent-2:     #a78bfa;
    --success:      #34d399;
    --warning:      #fbbf24;
    --danger:       #f87171;
    --critical:     #ef4444;
    --text-primary: #e8eaf0;
    --text-muted:   #6b7280;
    --border:       rgba(255,255,255,0.07);
    --radius:       10px;
}

/* ── Base ── */
html, body, [data-testid="stAppViewContainer"] {
    background: var(--bg-base) !important;
    font-family: 'DM Sans', sans-serif;
    color: var(--text-primary);
}

[data-testid="stSidebar"] {
    background: var(--bg-surface) !important;
    border-right: 1px solid var(--border);
}

.block-container { padding-top: 1.8rem !important; max-width: 100% !important; }

/* ── Hide default streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }

/* ── Logo area ── */
.logo-wrap {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 0.2rem;
}
.logo-icon {
    width: 44px; height: 44px;
    background: linear-gradient(135deg, var(--accent), var(--accent-2));
    border-radius: 12px;
    display: flex; align-items: center; justify-content: center;
    font-size: 22px;
    box-shadow: 0 0 20px var(--accent-glow);
}
.logo-text {
    font-family: 'Syne', sans-serif;
    font-size: 2rem;
    font-weight: 800;
    background: linear-gradient(90deg, var(--accent), var(--accent-2));
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    line-height: 1;
}
.logo-caption {
    font-size: 0.82rem;
    color: var(--text-muted);
    font-weight: 300;
    letter-spacing: 0.02em;
    margin-bottom: 1.2rem;
}

/* ── Section headers ── */
.section-header {
    font-family: 'Syne', sans-serif;
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--text-muted);
    margin-bottom: 0.6rem;
    display: flex;
    align-items: center;
    gap: 8px;
}
.section-header::after {
    content: '';
    flex: 1;
    height: 1px;
    background: var(--border);
}

/* ── Run button ── */
.stButton > button {
    width: 100%;
    background: linear-gradient(135deg, var(--accent), var(--accent-2)) !important;
    color: white !important;
    border: none !important;
    border-radius: var(--radius) !important;
    padding: 0.65rem 1.2rem !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.95rem !important;
    letter-spacing: 0.04em !important;
    cursor: pointer !important;
    transition: all 0.2s !important;
    box-shadow: 0 4px 20px var(--accent-glow) !important;
}
.stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 28px rgba(91,138,240,0.35) !important;
}
.stButton > button:active { transform: translateY(0) !important; }

/* ── Selectboxes & inputs ── */
[data-testid="stSelectbox"] > div > div,
[data-testid="stTextInput"] > div > div > input {
    background: var(--bg-elevated) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius) !important;
    color: var(--text-primary) !important;
    font-family: 'DM Sans', sans-serif !important;
}
[data-testid="stTextInput"] > div > div > input[type="password"] {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.8rem !important;
}

/* ── Severity badges ── */
.badge {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 20px;
    font-size: 0.72rem;
    font-family: 'JetBrains Mono', monospace;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
}
.badge-low      { background: rgba(52,211,153,0.15); color: #34d399; border: 1px solid rgba(52,211,153,0.3); }
.badge-medium   { background: rgba(251,191,36,0.15);  color: #fbbf24; border: 1px solid rgba(251,191,36,0.3); }
.badge-high     { background: rgba(248,113,113,0.15); color: #f87171; border: 1px solid rgba(248,113,113,0.3); }
.badge-critical { background: rgba(239,68,68,0.2);   color: #ef4444; border: 1px solid rgba(239,68,68,0.4); }

/* ── Result cards ── */
.result-card {
    background: var(--bg-elevated);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1rem 1.2rem;
    margin-bottom: 0.75rem;
}
.result-card-title {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-bottom: 0.4rem;
}
.result-card-value {
    font-size: 0.9rem;
    color: var(--text-primary);
    line-height: 1.6;
}

/* ── Issue list items ── */
.issue-item {
    background: var(--bg-hover);
    border-left: 3px solid var(--accent);
    border-radius: 0 6px 6px 0;
    padding: 0.5rem 0.8rem;
    margin-bottom: 0.4rem;
    font-size: 0.85rem;
    line-height: 1.5;
}

/* ── Code block ── */
.code-block {
    background: #0a0c10;
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1rem;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.78rem;
    line-height: 1.7;
    white-space: pre-wrap;
    word-break: break-word;
    color: #a9b1d6;
    overflow-x: auto;
}

/* ── Empty state ── */
.empty-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    height: 420px;
    gap: 12px;
    color: var(--text-muted);
    border: 1px dashed var(--border);
    border-radius: var(--radius);
}
.empty-state-icon { font-size: 2.4rem; opacity: 0.4; }
.empty-state-text { font-size: 0.88rem; text-align: center; line-height: 1.6; }

/* ── Tabs ── */
[data-testid="stTabs"] [data-baseweb="tab-list"] {
    background: var(--bg-elevated) !important;
    border-radius: var(--radius) !important;
    padding: 4px !important;
    gap: 2px !important;
    border-bottom: none !important;
}
[data-testid="stTabs"] [data-baseweb="tab"] {
    background: transparent !important;
    border-radius: 8px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.82rem !important;
    font-weight: 500 !important;
    color: var(--text-muted) !important;
    padding: 6px 14px !important;
}
[data-testid="stTabs"] [aria-selected="true"] {
    background: var(--bg-hover) !important;
    color: var(--text-primary) !important;
}

/* ── Sidebar model pill ── */
.model-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: var(--bg-elevated);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 4px 10px;
    font-size: 0.72rem;
    font-family: 'JetBrains Mono', monospace;
    color: var(--text-muted);
    margin-top: 6px;
}
.free-dot  { width:7px; height:7px; border-radius:50%; background: var(--success); display:inline-block; }
.paid-dot  { width:7px; height:7px; border-radius:50%; background: var(--warning); display:inline-block; }

/* ── Spinner ── */
[data-testid="stSpinner"] { color: var(--accent) !important; }

/* ── Divider ── */
hr { border-color: var(--border) !important; margin: 1rem 0 !important; }

/* ── Slider ── */
[data-testid="stSlider"] .st-emotion-cache-1vzeuhh { color: var(--accent) !important; }
</style>
""", unsafe_allow_html=True)


# ── Helper: severity badge ────────────────────────────────────
def severity_badge(score: int) -> str:
    if score <= 3:
        return f'<span class="badge badge-low">Low {score}/10</span>'
    elif score <= 5:
        return f'<span class="badge badge-medium">Medium {score}/10</span>'
    elif score <= 7:
        return f'<span class="badge badge-high">High {score}/10</span>'
    else:
        return f'<span class="badge badge-critical">Critical {score}/10</span>'


# ── Sidebar ───────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div class="logo-wrap">
        <div class="logo-icon">⚗️</div>
        <div class="logo-text">CodeSage</div>
    </div>
    <div class="logo-caption">AI code review — bugs · security · complexity · refactor</div>
    """, unsafe_allow_html=True)

    st.divider()

    # ── Model selection ───────────────────────────────────────
    st.markdown('<div class="section-header">Model</div>', unsafe_allow_html=True)

    all_models = MODEL_REGISTRY
    model_labels = {m.model_id: f"{'🟢' if m.is_free else '🟡'} {m.display_name}" for m in all_models}
    model_ids = list(model_labels.keys())

    selected_model_id = st.selectbox(
        "Model",
        options=model_ids,
        format_func=lambda x: model_labels[x],
        index=2,   # defaults to llama-3.3-70b-versatile
        label_visibility="collapsed"
    )

    # Show best_for tooltip
    selected_config = next(m for m in all_models if m.model_id == selected_model_id)
    free_label = "Free · Groq" if selected_config.is_free else "Paid · OpenAI"
    st.markdown(
        f'<div class="model-pill">'
        f'<span class="{"free-dot" if selected_config.is_free else "paid-dot"}"></span>'
        f'{free_label} &nbsp;·&nbsp; {selected_config.best_for}'
        f'</div>',
        unsafe_allow_html=True
    )

    st.markdown("<br>", unsafe_allow_html=True)

    # ── API Keys ──────────────────────────────────────────────
    st.markdown('<div class="section-header">API Keys</div>', unsafe_allow_html=True)

    if not selected_config.is_free:
        openai_key = st.text_input("OpenAI API Key", type="password", placeholder="sk-...")
        import os
        if openai_key:
            os.environ["OPENAI_API_KEY"] = openai_key
    else:
        groq_key = st.text_input("Groq API Key", type="password", placeholder="gsk_...")
        import os
        if groq_key:
            os.environ["GROQ_API_KEY"] = groq_key

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Run button ────────────────────────────────────────────
    st.markdown('<div class="section-header">Review</div>', unsafe_allow_html=True)
    run_clicked = st.button("⚗️ Run Analysis", use_container_width=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.divider()

    # ── About ─────────────────────────────────────────────────
    st.markdown("""
    <div style="font-size:0.72rem; color:#4b5563; line-height:1.8;">
    🟢 Free models via Groq<br>
    🟡 Paid models via OpenAI<br>
    🔒 Keys stored in session only<br>
    ⚡ 4 analyses run in parallel
    </div>
    """, unsafe_allow_html=True)


# ── Main layout ───────────────────────────────────────────────
st.markdown("""
<div class="logo-wrap" style="margin-bottom:0.1rem">
    <div class="logo-icon">⚗️</div>
    <div class="logo-text">CodeSage</div>
</div>
<div class="logo-caption">Paste your code, pick a model, run analysis. Four expert reviewers in one shot.</div>
<hr>
""", unsafe_allow_html=True)

editor_col, results_col = st.columns([1, 1], gap="large")

# ── Editor column ─────────────────────────────────────────────
with editor_col:
    st.markdown('<div class="section-header">📝 &nbsp;Your Code</div>', unsafe_allow_html=True)

    language = st.selectbox(
        "Language",
        ["Python", "JavaScript", "TypeScript", "Java", "C++", "Go", "Rust", "SQL"],
        label_visibility="collapsed"
    )

    ACE_LANG_MAP = {
        "Python": "python", "JavaScript": "javascript",
        "TypeScript": "typescript", "Java": "java",
        "C++": "c_cpp", "Go": "golang", "Rust": "rust", "SQL": "sql",
    }

    code_input = st_ace(
        placeholder="# Paste your code here...",
        language=ACE_LANG_MAP[language],
        theme="tomorrow_night",
        font_size=14,
        tab_size=4,
        show_gutter=True,
        show_print_margin=False,
        wrap=False,
        auto_update=True,
        height=520,
        key="code_editor",
    )

# ── Results column ────────────────────────────────────────────
with results_col:
    st.markdown('<div class="section-header">📊 &nbsp;Analysis Results</div>', unsafe_allow_html=True)

    # ── Run logic ─────────────────────────────────────────────
    if run_clicked:
        if not code_input or not code_input.strip():
            st.warning("Please paste some code in the editor first.", icon="✏️")

        elif selected_config.is_free and not os.environ.get("GROQ_API_KEY"):
            st.error("Please enter your Groq API key in the sidebar.", icon="🔑")

        elif not selected_config.is_free and not os.environ.get("OPENAI_API_KEY"):
            st.error("Please enter your OpenAI API key in the sidebar.", icon="🔑")

        elif len(code_input.strip()) < 10:
            st.warning("That doesn't look like real code. Please paste a larger snippet.", icon="🤔")

        else:
            with st.spinner("Running 4 analyses in parallel..."):
                try:
                    results = run_review(
                        code=code_input,
                        language=language,
                        model_id=selected_model_id,
                    )
                    st.session_state["results"] = results
                    st.session_state["reviewed_model"] = selected_config.display_name
                except Exception as e:
                    err = str(e)
                    if "api_key" in err.lower() or "401" in err:
                        st.error("Invalid API key. Please check your key in the sidebar.", icon="🔑")
                    elif "rate_limit" in err.lower() or "429" in err:
                        st.error("Rate limit hit. Wait a moment and try again.", icon="⏳")
                    elif "model" in err.lower() and "decommission" in err.lower():
                        st.error("This model has been deprecated. Please select a different one.", icon="🤖")
                    else:
                        st.error(f"Something went wrong: {err}", icon="❌")
                    st.session_state["results"] = None

    # ── Render results ────────────────────────────────────────
    if st.session_state.get("results"):
        results = st.session_state["results"]
        model_name = st.session_state.get("reviewed_model", "")

        st.markdown(
            f'<div style="font-size:0.75rem; color:#4b5563; margin-bottom:0.8rem;">'
            f'Reviewed with <b style="color:#6b7280">{model_name}</b></div>',
            unsafe_allow_html=True
        )

        tab_bugs, tab_security, tab_complexity, tab_refactor = st.tabs([
            "🐛 Bugs", "🔒 Security", "📈 Complexity", "✨ Refactor"
        ])

        # ── Bugs tab ──────────────────────────────────────────
        with tab_bugs:
            d = results.get("bugs", {})
            if "error" in d:
                st.error(d["error"])
            else:
                st.markdown(severity_badge(d.get("severity", 0)), unsafe_allow_html=True)
                st.markdown(f"**{d.get('bugs_found', len(d.get('bugs', [])))} issue(s) found**")
                st.markdown("<br>", unsafe_allow_html=True)
                for bug in d.get("bugs", []):
                    st.markdown(f'<div class="issue-item">🐛 {bug}</div>', unsafe_allow_html=True)
                if d.get("suggestion"):
                    st.markdown('<div class="result-card"><div class="result-card-title">💡 Suggestion</div>'
                                f'<div class="result-card-value">{d["suggestion"]}</div></div>',
                                unsafe_allow_html=True)

        # ── Security tab ──────────────────────────────────────
        with tab_security:
            d = results.get("security", {})
            if "error" in d:
                st.error(d["error"])
            else:
                st.markdown(severity_badge(d.get("severity", 0)), unsafe_allow_html=True)
                st.markdown(f"**{d.get('vulnerabilities_found', len(d.get('vulnerabilities', [])))} vulnerability(ies) found**")
                st.markdown("<br>", unsafe_allow_html=True)
                for vuln in d.get("vulnerabilities", []):
                    st.markdown(f'<div class="issue-item">🔒 {vuln}</div>', unsafe_allow_html=True)
                if d.get("suggestion"):
                    st.markdown('<div class="result-card"><div class="result-card-title">💡 Suggestion</div>'
                                f'<div class="result-card-value">{d["suggestion"]}</div></div>',
                                unsafe_allow_html=True)

        # ── Complexity tab ────────────────────────────────────
        with tab_complexity:
            d = results.get("complexity", {})
            if "error" in d:
                st.error(d["error"])
            else:
                st.markdown(severity_badge(d.get("severity", 0)), unsafe_allow_html=True)
                st.markdown("<br>", unsafe_allow_html=True)

                m1, m2, m3 = st.columns(3)
                with m1:
                    st.markdown('<div class="result-card"><div class="result-card-title">Time</div>'
                                f'<div class="result-card-value" style="font-family:\'JetBrains Mono\',monospace;font-size:1.1rem;color:#5b8af0">{d.get("time_complexity","—")}</div></div>',
                                unsafe_allow_html=True)
                with m2:
                    st.markdown('<div class="result-card"><div class="result-card-title">Space</div>'
                                f'<div class="result-card-value" style="font-family:\'JetBrains Mono\',monospace;font-size:1.1rem;color:#a78bfa">{d.get("space_complexity","—")}</div></div>',
                                unsafe_allow_html=True)
                with m3:
                    score = d.get("readability_score", 0)
                    color = "#34d399" if score >= 7 else "#fbbf24" if score >= 4 else "#f87171"
                    st.markdown(f'<div class="result-card"><div class="result-card-title">Readability</div>'
                                f'<div class="result-card-value" style="font-family:\'JetBrains Mono\',monospace;font-size:1.1rem;color:{color}">{score}/10</div></div>',
                                unsafe_allow_html=True)

                for issue in d.get("issues", []):
                    st.markdown(f'<div class="issue-item">📈 {issue}</div>', unsafe_allow_html=True)
                if d.get("suggestion"):
                    st.markdown('<div class="result-card"><div class="result-card-title">💡 Suggestion</div>'
                                f'<div class="result-card-value">{d["suggestion"]}</div></div>',
                                unsafe_allow_html=True)

        # ── Refactor tab ──────────────────────────────────────
        with tab_refactor:
            d = results.get("refactor", {})
            if "error" in d:
                st.error(d["error"])
            else:
                st.markdown("**Improvements made:**")
                for imp in d.get("improvements_made", []):
                    st.markdown(f'<div class="issue-item">✨ {imp}</div>', unsafe_allow_html=True)
                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown("**Refactored code:**")
                refactored = d.get("refactored_code", "")
                refactored = refactored.replace("```python", "").replace("```", "").strip()
                st.markdown(f'<div class="code-block">{refactored}</div>', unsafe_allow_html=True)

    else:
        if not run_clicked:
            st.markdown("""
            <div class="empty-state">
                <div class="empty-state-icon">⚗️</div>
                <div class="empty-state-text">
                    Paste your code in the editor<br>
                    and click <b>Run Analysis</b> in the sidebar
                </div>
            </div>
            """, unsafe_allow_html=True)