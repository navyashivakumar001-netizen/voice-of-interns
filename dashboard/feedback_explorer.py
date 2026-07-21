"""
Voice of Interns™ — Feedback Explorer Page

Fully functional explorer that reads processed feedback from the SQLite
database and provides search, multi-dimensional filtering, a sortable
data table, summary statistics, and CSV export.
"""

import io
import logging
from datetime import datetime, timedelta
from typing import Optional

import pandas as pd
import streamlit as st

from database.db import get_connection

logger = logging.getLogger("voi.dashboard.feedback_explorer")

# ── SQL query that joins processed feedback with dominant sentiment ──────────
_EXPLORER_SQL = """
SELECT
    fp.id,
    fp.feedback_id,
    fp.intern_name,
    fp.intern_id,
    fp.batch,
    fp.session_name,
    fp.trainer_name,
    fp.session_date,
    fp.trainer_rating,
    fp.session_rating,
    fp.communication_rating,
    fp.practical_examples_rating,
    fp.doubt_clarification_rating,
    fp.overall_satisfaction_rating,
    fp.liked_most_clean          AS liked_most,
    fp.improvement_feedback_clean AS improvement_feedback,
    fp.suggestions_text_clean     AS suggestions,
    fp.combined_feedback_clean    AS combined_feedback,
    fp.processed_at,
    -- Dominant sentiment for the row (highest confidence per feedback)
    COALESCE(
        (SELECT sr.sentiment
         FROM sentiment_results sr
         WHERE sr.processed_feedback_id = fp.id
         ORDER BY sr.confidence_score DESC
         LIMIT 1),
        'N/A'
    ) AS sentiment
FROM feedback_processed fp
ORDER BY fp.session_date DESC, fp.id DESC
"""


def _load_feedback_dataframe() -> pd.DataFrame:
    """Load all processed feedback rows into a DataFrame."""
    try:
        conn = get_connection()
        df = pd.read_sql_query(_EXPLORER_SQL, conn)
        conn.close()
    except Exception as exc:
        logger.error("Failed to load feedback data: %s", exc)
        return pd.DataFrame()

    # Coerce types -----------------------------------------------------------
    if not df.empty:
        date_col = "session_date"
        if date_col in df.columns:
            df[date_col] = pd.to_datetime(df[date_col], errors="coerce")

        rating_cols = [
            "trainer_rating",
            "session_rating",
            "communication_rating",
            "practical_examples_rating",
            "doubt_clarification_rating",
            "overall_satisfaction_rating",
        ]
        for rc in rating_cols:
            if rc in df.columns:
                df[rc] = pd.to_numeric(df[rc], errors="coerce")

    return df


def _compute_statistics(df: pd.DataFrame) -> dict:
    """Return a dict of summary statistics for the (filtered) DataFrame."""
    stats: dict = {"total": len(df)}

    rating_cols = [
        "trainer_rating",
        "session_rating",
        "communication_rating",
        "practical_examples_rating",
        "doubt_clarification_rating",
        "overall_satisfaction_rating",
    ]
    for rc in rating_cols:
        if rc in df.columns and not df[rc].dropna().empty:
            stats[f"avg_{rc}"] = round(df[rc].mean(), 2)
        else:
            stats[f"avg_{rc}"] = None

    if "sentiment" in df.columns:
        sentiment_counts = df["sentiment"].value_counts()
        for label in ("positive", "neutral", "negative", "N/A"):
            stats[f"sentiment_{label}"] = int(sentiment_counts.get(label, 0))
    else:
        for label in ("positive", "neutral", "negative", "N/A"):
            stats[f"sentiment_{label}"] = 0

    stats["unique_trainers"] = int(df["trainer_name"].nunique()) if "trainer_name" in df.columns else 0
    stats["unique_batches"] = int(df["batch"].nunique()) if "batch" in df.columns else 0
    stats["unique_sessions"] = int(df["session_name"].nunique()) if "session_name" in df.columns else 0

    return stats


def _to_csv_bytes(df: pd.DataFrame) -> bytes:
    """Convert a DataFrame to UTF-8 CSV bytes for download."""
    buf = io.BytesIO()
    df.to_csv(buf, index=False, encoding="utf-8")
    return buf.getvalue()


# ═════════════════════════════════════════════════════════════════════════════
# Public entry-point called from app.py
# ═════════════════════════════════════════════════════════════════════════════

def render_feedback_explorer() -> None:
    """Render the fully functional Feedback Explorer page."""

    st.markdown("# 🔍 Feedback Explorer")
    st.caption("Search, filter, and export processed feedback records.")

    # Load data ---------------------------------------------------------------
    with st.spinner("Loading feedback data from database…"):
        df_all = _load_feedback_dataframe()

    if df_all.empty:
        st.warning(
            "No processed feedback records found in the database. "
            "Upload and process a CSV first via **📥 Upload Data**."
        )
        return

    # ── Sidebar-style filter controls (rendered in main area for clarity) ────
    st.markdown(
        '<div class="section-header">🎛️ Filters</div>',
        unsafe_allow_html=True,
    )

    filter_cols = st.columns([2, 2, 2, 2, 2])

    # 1. Trainer filter
    trainers = sorted(df_all["trainer_name"].dropna().unique().tolist())
    with filter_cols[0]:
        selected_trainers = st.multiselect(
            "Trainer",
            options=trainers,
            default=[],
            placeholder="All trainers",
        )

    # 2. Batch filter
    batches = sorted(df_all["batch"].dropna().unique().tolist())
    with filter_cols[1]:
        selected_batches = st.multiselect(
            "Batch",
            options=batches,
            default=[],
            placeholder="All batches",
        )

    # 3. Sentiment filter
    sentiments = sorted(df_all["sentiment"].dropna().unique().tolist())
    with filter_cols[2]:
        selected_sentiments = st.multiselect(
            "Sentiment",
            options=sentiments,
            default=[],
            placeholder="All sentiments",
        )

    # 4. Min overall satisfaction rating
    with filter_cols[3]:
        min_rating = st.selectbox(
            "Min Rating (Overall Satisfaction)",
            options=[None, 1, 2, 3, 4, 5],
            format_func=lambda x: "Any" if x is None else f"≥ {x}",
            index=0,
        )

    # 5. Max overall satisfaction rating
    with filter_cols[4]:
        max_rating = st.selectbox(
            "Max Rating (Overall Satisfaction)",
            options=[None, 1, 2, 3, 4, 5],
            format_func=lambda x: "Any" if x is None else f"≤ {x}",
            index=0,
        )

    # Date range filter -------------------------------------------------------
    date_cols = st.columns([3, 3, 6])
    has_dates = df_all["session_date"].notna().any()
    if has_dates:
        min_date = df_all["session_date"].min().date()
        max_date = df_all["session_date"].max().date()
    else:
        min_date = datetime.today().date() - timedelta(days=365)
        max_date = datetime.today().date()

    with date_cols[0]:
        start_date = st.date_input("From Date", value=min_date, min_value=min_date, max_value=max_date)
    with date_cols[1]:
        end_date = st.date_input("To Date", value=max_date, min_value=min_date, max_value=max_date)

    # Free-text search --------------------------------------------------------
    with date_cols[2]:
        search_query = st.text_input(
            "🔎 Search feedback text",
            placeholder="Type keywords to search across all text fields…",
        )

    # ── Apply filters ───────────────────────────────────────────────────────
    df = df_all.copy()

    if selected_trainers:
        df = df[df["trainer_name"].isin(selected_trainers)]

    if selected_batches:
        df = df[df["batch"].isin(selected_batches)]

    if selected_sentiments:
        df = df[df["sentiment"].isin(selected_sentiments)]

    if min_rating is not None and "overall_satisfaction_rating" in df.columns:
        df = df[df["overall_satisfaction_rating"] >= min_rating]

    if max_rating is not None and "overall_satisfaction_rating" in df.columns:
        df = df[df["overall_satisfaction_rating"] <= max_rating]

    if has_dates:
        df = df[
            (df["session_date"].dt.date >= start_date)
            & (df["session_date"].dt.date <= end_date)
        ]

    if search_query.strip():
        query_lower = search_query.strip().lower()
        text_cols = [
            "liked_most",
            "improvement_feedback",
            "suggestions",
            "combined_feedback",
            "intern_name",
            "session_name",
        ]
        mask = pd.Series(False, index=df.index)
        for tc in text_cols:
            if tc in df.columns:
                mask = mask | df[tc].fillna("").str.lower().str.contains(query_lower, regex=False)
        df = df[mask]

    # ── Statistics for filtered results ─────────────────────────────────────
    stats = _compute_statistics(df)

    st.markdown(
        '<div class="section-header">📊 Filtered Statistics</div>',
        unsafe_allow_html=True,
    )

    kpi_cols = st.columns(6)
    kpi_items = [
        ("Records", f"{stats['total']:,}"),
        ("Avg Trainer Rating", str(stats["avg_trainer_rating"]) if stats["avg_trainer_rating"] is not None else "—"),
        ("Avg Session Rating", str(stats["avg_session_rating"]) if stats["avg_session_rating"] is not None else "—"),
        ("Positive", str(stats["sentiment_positive"])),
        ("Neutral", str(stats["sentiment_neutral"])),
        ("Negative", str(stats["sentiment_negative"])),
    ]
    for col, (label, value) in zip(kpi_cols, kpi_items):
        with col:
            st.markdown(
                f"""
                <div class="kpi-card">
                    <div class="kpi-value">{value}</div>
                    <div class="kpi-label">{label}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # Second row of stats
    kpi_cols2 = st.columns(6)
    kpi_items2 = [
        ("Avg Communication", str(stats["avg_communication_rating"]) if stats["avg_communication_rating"] is not None else "—"),
        ("Avg Practical", str(stats["avg_practical_examples_rating"]) if stats["avg_practical_examples_rating"] is not None else "—"),
        ("Avg Doubt Clarif.", str(stats["avg_doubt_clarification_rating"]) if stats["avg_doubt_clarification_rating"] is not None else "—"),
        ("Avg Satisfaction", str(stats["avg_overall_satisfaction_rating"]) if stats["avg_overall_satisfaction_rating"] is not None else "—"),
        ("Unique Trainers", str(stats["unique_trainers"])),
        ("Unique Batches", str(stats["unique_batches"])),
    ]
    for col, (label, value) in zip(kpi_cols2, kpi_items2):
        with col:
            st.markdown(
                f"""
                <div class="kpi-card">
                    <div class="kpi-value">{value}</div>
                    <div class="kpi-label">{label}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("")  # spacer

    # ── Sortable data table ─────────────────────────────────────────────────
    st.markdown(
        '<div class="section-header">📋 Feedback Records</div>',
        unsafe_allow_html=True,
    )

    # Let the user choose which columns to display
    display_columns_default = [
        "feedback_id",
        "intern_name",
        "batch",
        "trainer_name",
        "session_name",
        "session_date",
        "trainer_rating",
        "session_rating",
        "overall_satisfaction_rating",
        "sentiment",
        "combined_feedback",
    ]
    available_columns = [c for c in df.columns.tolist() if c != "id"]
    default_display = [c for c in display_columns_default if c in available_columns]

    selected_columns = st.multiselect(
        "Display columns",
        options=available_columns,
        default=default_display,
    )

    if not selected_columns:
        selected_columns = default_display

    # Sort controls
    sort_cols = st.columns([3, 2, 7])
    with sort_cols[0]:
        sort_by = st.selectbox("Sort by", options=selected_columns, index=0)
    with sort_cols[1]:
        sort_order = st.radio("Order", options=["Descending", "Ascending"], horizontal=True)

    df_display = df[selected_columns].copy()

    # Format session_date for display
    if "session_date" in df_display.columns:
        df_display["session_date"] = df_display["session_date"].dt.strftime("%Y-%m-%d").fillna("")

    ascending = sort_order == "Ascending"
    df_display = df_display.sort_values(by=sort_by, ascending=ascending, na_position="last")

    st.dataframe(
        df_display,
        use_container_width=True,
        height=500,
        hide_index=True,
    )

    # ── CSV Export ──────────────────────────────────────────────────────────
    st.markdown(
        '<div class="section-header">📥 Export</div>',
        unsafe_allow_html=True,
    )

    export_cols = st.columns([3, 9])
    with export_cols[0]:
        export_scope = st.radio(
            "Export scope",
            options=["Filtered results", "All records"],
            horizontal=True,
        )

    df_export = df if export_scope == "Filtered results" else df_all
    # Drop internal id column for export
    if "id" in df_export.columns:
        df_export = df_export.drop(columns=["id"])

    csv_bytes = _to_csv_bytes(df_export)
    timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename_csv = f"feedback_export_{timestamp_str}.csv"
    filename_xlsx = f"feedback_export_{timestamp_str}.xlsx"

    export_btn_cols = st.columns(2)
    with export_btn_cols[0]:
        st.download_button(
            label=f"⬇️ Download CSV ({len(df_export):,} rows)",
            data=csv_bytes,
            file_name=filename_csv,
            mime="text/csv",
        )
    with export_btn_cols[1]:
        try:
            xlsx_buf = io.BytesIO()
            with pd.ExcelWriter(xlsx_buf, engine="openpyxl") as writer:
                df_export.to_excel(writer, index=False, sheet_name="Feedback")
            xlsx_bytes = xlsx_buf.getvalue()
            st.download_button(
                label=f"⬇️ Download Excel ({len(df_export):,} rows)",
                data=xlsx_bytes,
                file_name=filename_xlsx,
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        except ImportError:
            st.caption("Install `openpyxl` for Excel export: `pip install openpyxl`")

