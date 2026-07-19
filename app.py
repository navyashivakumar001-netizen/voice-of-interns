"""
Voice of Interns™ — Enterprise Training Feedback & Learning Analytics Platform

Main Streamlit application entry-point.
Run with:  streamlit run app.py
"""

import streamlit as st
import logging

# ── Initialise configuration & logging on first import ───────────────
from config.settings import (
    APP_NAME,
    APP_VERSION,
    APP_ENV,
    setup_logging,
    ensure_directories,
)

# Ensure directories exist & configure logging once
ensure_directories()
logger = setup_logging()
logger.info("Starting %s v%s [%s]", APP_NAME, APP_VERSION, APP_ENV)

# ═══════════════════════════════════════════════════════════════════════
# Page configuration (must be the first Streamlit command)
# ═══════════════════════════════════════════════════════════════════════
st.set_page_config(
    page_title=f"{APP_NAME} — Analytics Dashboard",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ═══════════════════════════════════════════════════════════════════════
# Custom CSS — premium enterprise look
# ═══════════════════════════════════════════════════════════════════════
st.markdown(
    """
    <style>
    /* ── Import Google Font ───────────────────────────────── */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    /* ── Global ───────────────────────────────────────────── */
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* ── Sidebar ──────────────────────────────────────────── */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%);
    }
    section[data-testid="stSidebar"] .stMarkdown h1,
    section[data-testid="stSidebar"] .stMarkdown h2,
    section[data-testid="stSidebar"] .stMarkdown h3,
    section[data-testid="stSidebar"] .stMarkdown p,
    section[data-testid="stSidebar"] .stMarkdown span,
    section[data-testid="stSidebar"] .stMarkdown label {
        color: #e2e8f0 !important;
    }

    /* ── KPI Card ─────────────────────────────────────────── */
    .kpi-card {
        background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 1.25rem 1.5rem;
        text-align: center;
        box-shadow: 0 1px 3px rgba(0,0,0,0.06);
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }
    .kpi-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.10);
    }
    .kpi-value {
        font-size: 2rem;
        font-weight: 700;
        color: #0f172a;
        line-height: 1.2;
    }
    .kpi-label {
        font-size: 0.85rem;
        font-weight: 500;
        color: #64748b;
        margin-top: 0.25rem;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }

    /* ── Section Header ───────────────────────────────────── */
    .section-header {
        font-size: 1.1rem;
        font-weight: 600;
        color: #334155;
        border-bottom: 2px solid #3b82f6;
        padding-bottom: 0.4rem;
        margin-top: 1.5rem;
        margin-bottom: 1rem;
    }

    /* ── Status Badge ─────────────────────────────────────── */
    .status-badge {
        display: inline-block;
        padding: 0.2rem 0.65rem;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.03em;
    }
    .status-ok   { background: #dcfce7; color: #166534; }
    .status-warn { background: #fef9c3; color: #854d0e; }
    .status-err  { background: #fee2e2; color: #991b1b; }

    /* ── Hide Streamlit branding ──────────────────────────── */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    </style>
    """,
    unsafe_allow_html=True,
)


# ═══════════════════════════════════════════════════════════════════════
# Helper — render a KPI card
# ═══════════════════════════════════════════════════════════════════════
def kpi_card(label: str, value: str) -> None:
    """Render a styled KPI metric card."""
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-value">{value}</div>
            <div class="kpi-label">{label}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ═══════════════════════════════════════════════════════════════════════
# Sidebar navigation
# ═══════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("## 🎓 Voice of Interns™")
    st.caption(f"v{APP_VERSION} · {APP_ENV}")
    st.markdown("---")

    page = st.radio(
        "Navigation",
        options=[
            "🏠 Executive Overview",
            "👨‍🏫 Trainer Analytics",
            "📋 Session Analytics",
            "📦 Batch Analytics",
            "🧠 Feedback Intelligence",
            "🔍 Feedback Explorer",
        ],
        label_visibility="collapsed",
    )

    st.markdown("---")
    st.markdown(
        '<p style="color:#94a3b8;font-size:0.75rem;text-align:center;">'
        "© 2025 Voice of Interns™</p>",
        unsafe_allow_html=True,
    )


# ═══════════════════════════════════════════════════════════════════════
# Page rendering (stubs — real pages will be added in Phase 11)
# ═══════════════════════════════════════════════════════════════════════
def render_executive_overview() -> None:
    st.markdown("# 🏠 Executive Overview")
    st.info(
        "📊 **Dashboard coming soon.** "
        "Complete Phases 2–10 to populate this view with live analytics."
    )
    # Placeholder KPI row
    cols = st.columns(5)
    placeholders = [
        ("Total Feedback", "—"),
        ("Avg Session Rating", "—"),
        ("Avg Trainer Rating", "—"),
        ("Overall Satisfaction", "—"),
        ("Positive Sentiment", "—"),
    ]
    for col, (label, value) in zip(cols, placeholders):
        with col:
            kpi_card(label, value)


def render_trainer_analytics() -> None:
    st.markdown("# 👨‍🏫 Trainer Analytics")
    st.info("🔧 This page will be available after Phase 10 — KPI Analytics.")


def render_session_analytics() -> None:
    st.markdown("# 📋 Session Analytics")
    st.info("🔧 This page will be available after Phase 10 — KPI Analytics.")


def render_batch_analytics() -> None:
    st.markdown("# 📦 Batch Analytics")
    st.info("🔧 This page will be available after Phase 10 — KPI Analytics.")


def render_feedback_intelligence() -> None:
    st.markdown("# 🧠 Feedback Intelligence")
    st.info("🔧 This page will be available after Phase 10 — KPI Analytics.")


def render_feedback_explorer() -> None:
    st.markdown("# 🔍 Feedback Explorer")
    st.info("🔧 This page will be available after Phase 11 — Dashboard.")


# ── Route to selected page ──────────────────────────────────────────
PAGE_MAP = {
    "🏠 Executive Overview": render_executive_overview,
    "👨‍🏫 Trainer Analytics": render_trainer_analytics,
    "📋 Session Analytics": render_session_analytics,
    "📦 Batch Analytics": render_batch_analytics,
    "🧠 Feedback Intelligence": render_feedback_intelligence,
    "🔍 Feedback Explorer": render_feedback_explorer,
}

render_fn = PAGE_MAP.get(page, render_executive_overview)
render_fn()
