"""
Voice of Interns™ — Batch Analytics Dashboard
Batch-level comparison charts and analytics from SQLite.
"""

import logging
import pandas as pd
import plotly.express as px
import streamlit as st

from database.db import get_connection

logger = logging.getLogger("voi.dashboard.batch_analytics")


def _load_batch_data() -> pd.DataFrame:
    """Load batch-level aggregated data."""
    try:
        with get_connection() as conn:
            df = pd.read_sql_query(
                """SELECT
                    batch,
                    COUNT(*) AS feedback_count,
                    ROUND(AVG(trainer_rating), 2) AS avg_trainer_rating,
                    ROUND(AVG(session_rating), 2) AS avg_session_rating,
                    ROUND(AVG(communication_rating), 2) AS avg_communication,
                    ROUND(AVG(practical_examples_rating), 2) AS avg_practical,
                    ROUND(AVG(doubt_clarification_rating), 2) AS avg_doubt,
                    ROUND(AVG(overall_satisfaction_rating), 2) AS avg_satisfaction
                FROM feedback_processed
                WHERE batch IS NOT NULL AND batch != ''
                GROUP BY batch
                ORDER BY avg_satisfaction DESC""",
                conn,
            )
        return df
    except Exception as exc:
        logger.error("Failed to load batch data: %s", exc)
        return pd.DataFrame()


def _load_batch_sentiment() -> pd.DataFrame:
    """Load sentiment breakdown per batch."""
    try:
        with get_connection() as conn:
            df = pd.read_sql_query(
                """SELECT
                    fp.batch,
                    sr.sentiment,
                    COUNT(*) AS cnt
                FROM sentiment_results sr
                JOIN feedback_processed fp ON sr.processed_feedback_id = fp.id
                WHERE fp.batch IS NOT NULL AND fp.batch != ''
                GROUP BY fp.batch, sr.sentiment
                ORDER BY fp.batch""",
                conn,
            )
        return df
    except Exception as exc:
        logger.error("Failed to load batch sentiment: %s", exc)
        return pd.DataFrame()


def render_batch_analytics() -> None:
    """Render the Batch Analytics page with live data."""
    st.markdown("# 📦 Batch Analytics")
    st.caption("Comparative analytics across all batches.")

    df = _load_batch_data()
    if df.empty:
        st.warning("No batch data available. Upload and process feedback first.")
        return

    # ── KPI Cards ────────────────────────────────────────────────────
    kpi_cols = st.columns(4)
    kpi_items = [
        ("Total Batches", str(len(df))),
        ("Best Batch", df.iloc[0]["batch"] if len(df) > 0 else "—"),
        ("Highest Avg Rating", str(df.iloc[0]["avg_satisfaction"]) if len(df) > 0 else "—"),
        ("Total Feedback", str(df["feedback_count"].sum())),
    ]
    for col, (label, value) in zip(kpi_cols, kpi_items):
        with col:
            st.markdown(
                f'<div class="kpi-card"><div class="kpi-value">{value}</div>'
                f'<div class="kpi-label">{label}</div></div>',
                unsafe_allow_html=True,
            )

    st.markdown("")

    # ── Batch Comparison Bar Chart ───────────────────────────────────
    st.markdown('<div class="section-header">📊 Batch Rating Comparison</div>', unsafe_allow_html=True)
    rating_cols = ["avg_trainer_rating", "avg_session_rating", "avg_communication", "avg_practical", "avg_doubt", "avg_satisfaction"]
    melted = df.melt(
        id_vars=["batch"],
        value_vars=rating_cols,
        var_name="Metric",
        value_name="Rating",
    )
    melted["Metric"] = melted["Metric"].str.replace("avg_", "").str.replace("_", " ").str.title()

    fig = px.bar(
        melted,
        x="batch",
        y="Rating",
        color="Metric",
        barmode="group",
        labels={"batch": "Batch", "Rating": "Average Rating"},
        color_discrete_sequence=px.colors.qualitative.Pastel,
    )
    fig.update_layout(margin=dict(t=30, b=30), height=400, xaxis_tickangle=-30)
    st.plotly_chart(fig, use_container_width=True)

    # ── Batch Sentiment Chart ────────────────────────────────────────
    sentiment_df = _load_batch_sentiment()
    if not sentiment_df.empty:
        st.markdown('<div class="section-header">🎯 Sentiment by Batch</div>', unsafe_allow_html=True)
        color_map = {"positive": "#22c55e", "neutral": "#f59e0b", "negative": "#ef4444"}
        fig = px.bar(
            sentiment_df,
            x="batch",
            y="cnt",
            color="sentiment",
            barmode="stack",
            labels={"batch": "Batch", "cnt": "Count", "sentiment": "Sentiment"},
            color_discrete_map=color_map,
        )
        fig.update_layout(margin=dict(t=30, b=30), height=350, xaxis_tickangle=-30)
        st.plotly_chart(fig, use_container_width=True)

    # ── Detailed Table ───────────────────────────────────────────────
    st.markdown('<div class="section-header">📋 Batch Details</div>', unsafe_allow_html=True)
    st.dataframe(df, use_container_width=True, hide_index=True, height=300)
