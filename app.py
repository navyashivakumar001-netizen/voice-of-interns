"""
Voice of Interns™ — Enterprise Training Feedback & Learning Analytics Platform

Main Streamlit application entry-point.
Run with:  streamlit run app.py
"""

import streamlit as st
import logging
from config.settings import (
    APP_NAME,
    APP_VERSION,
    APP_ENV,
    setup_logging,
    ensure_directories,
    RAW_DATA_DIR,
)
from database.db import initialize_database
from ingestion.csv_loader import load_csv
from ingestion.validator import run_validation
from cleaning.cleaner import run_cleaning

# Analytics services
from analytics.sentiment_analyzer import run_sentiment_analysis as run_sentiment_analytics
from services.complaint_service import run_complaint_detection
from services.suggestion_service import run_suggestion_extraction
from services.topic_service import run_topic_extraction

# Dashboard pages
from dashboard.home import render_home
from dashboard.executive_overview import render_executive_overview
from dashboard.trainer_analytics import render_trainer_analytics
from dashboard.session_analytics import render_session_analytics
from dashboard.batch_analytics import render_batch_analytics
from dashboard.feedback_intelligence import render_feedback_intelligence
from dashboard.feedback_explorer import render_feedback_explorer
from dashboard.reports import render_reports
from dashboard.settings import render_settings

# Ensure directories exist & configure logging once
ensure_directories()
# Initialize the SQLite database schema if not already present
initialize_database()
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
# Sidebar navigation
# ═══════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("## 🎓 Voice of Interns™")
    st.caption(f"v{APP_VERSION} · {APP_ENV}")
    st.markdown("---")

    page = st.radio(
        "Navigation",
        options=[
            "🏠 Home",
            "📥 Upload Data",
            "📊 Executive Overview",
            "👨‍🏫 Trainer Analytics",
            "🏫 Batch Analytics",
            "📅 Session Analytics",
            "🧠 Feedback Intelligence",
            "🔍 Feedback Explorer",
            "📑 Reports",
            "⚙️ Settings",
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
# Upload Data page — full pipeline
# ═══════════════════════════════════════════════════════════════════════
def render_upload_data() -> None:
    """Handle CSV upload, run the complete ingestion + analytics pipeline."""
    st.markdown("# 📥 Upload Feedback CSV")
    st.markdown(
        "Upload a CSV file containing raw feedback. "
        "The system will **validate → clean → analyze** and store the data."
    )

    uploaded_file = st.file_uploader(
        "Choose a CSV file", type=["csv"], accept_multiple_files=False
    )
    if uploaded_file is not None:
        # Sanitize filename
        safe_name = uploaded_file.name.replace("..", "").replace("/", "_").replace("\\", "_")
        dest_path = RAW_DATA_DIR / safe_name
        with open(dest_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        st.success(f"✅ File saved: `{safe_name}`")

        if st.button("🚀 Process CSV", type="primary"):
            with st.spinner("Processing pipeline running…"):
                # Step 1: Load CSV into raw table
                progress = st.progress(0, text="Loading CSV…")
                inserted, skipped, load_errors = load_csv(dest_path)
                progress.progress(15, text="Validating…")

                # Step 2: Validate
                validated, invalid = run_validation()
                progress.progress(30, text="Cleaning…")

                # Step 3: Clean
                cleaned, clean_errors = run_cleaning()
                progress.progress(50, text="Running sentiment analysis…")

                # Step 4: Sentiment Analysis
                try:
                    sentiment_analyzed, sentiment_errors = run_sentiment_analytics()
                except Exception as e:
                    sentiment_analyzed, sentiment_errors = 0, 1
                    logger.error(f"Sentiment analysis error: {e}")
                progress.progress(65, text="Detecting complaints…")

                # Step 5: Complaint Detection
                try:
                    complaints_detected, complaint_errors = run_complaint_detection()
                except Exception as e:
                    complaints_detected, complaint_errors = 0, 1
                    logger.error(f"Complaint detection error: {e}")
                progress.progress(80, text="Extracting suggestions & topics…")

                # Step 6: Suggestion Extraction
                try:
                    suggestions_extracted, suggestion_errors = run_suggestion_extraction()
                except Exception as e:
                    suggestions_extracted, suggestion_errors = 0, 1
                    logger.error(f"Suggestion extraction error: {e}")

                # Step 7: Topic Extraction
                try:
                    topics_extracted, topic_errors = run_topic_extraction()
                except Exception as e:
                    topics_extracted, topic_errors = 0, 1
                    logger.error(f"Topic extraction error: {e}")
                progress.progress(100, text="✅ Complete!")

            # Display summary
            st.success("✅ CSV processing complete — all analytics generated!")

            col1, col2 = st.columns(2)
            with col1:
                st.markdown("### 📂 Ingestion")
                st.markdown(
                    f"- **Rows Imported:** {inserted}\n"
                    f"- **Duplicates Skipped:** {skipped}\n"
                    f"- **Load Errors:** {load_errors}\n"
                    f"- **Validated Rows:** {validated}\n"
                    f"- **Invalid Rows:** {invalid}\n"
                    f"- **Cleaned Records:** {cleaned}\n"
                    f"- **Cleaning Errors:** {clean_errors}"
                )
            with col2:
                st.markdown("### 🧠 Analytics")
                st.markdown(
                    f"- **Sentiments Analyzed:** {sentiment_analyzed}\n"
                    f"- **Sentiment Errors:** {sentiment_errors}\n"
                    f"- **Complaints Detected:** {complaints_detected}\n"
                    f"- **Complaint Errors:** {complaint_errors}\n"
                    f"- **Suggestions Extracted:** {suggestions_extracted}\n"
                    f"- **Suggestion Errors:** {suggestion_errors}\n"
                    f"- **Topics Extracted:** {topics_extracted}\n"
                    f"- **Topic Errors:** {topic_errors}"
                )

            # Cleanup uploaded file
            try:
                dest_path.unlink()
            except Exception:
                pass


# ── Route to selected page ──────────────────────────────────────────
PAGE_MAP = {
    "🏠 Home": render_home,
    "📥 Upload Data": render_upload_data,
    "📊 Executive Overview": render_executive_overview,
    "👨‍🏫 Trainer Analytics": render_trainer_analytics,
    "🏫 Batch Analytics": render_batch_analytics,
    "📅 Session Analytics": render_session_analytics,
    "🧠 Feedback Intelligence": render_feedback_intelligence,
    "🔍 Feedback Explorer": render_feedback_explorer,
    "📑 Reports": render_reports,
    "⚙️ Settings": render_settings,
}

render_fn = PAGE_MAP.get(page, render_home)
render_fn()
