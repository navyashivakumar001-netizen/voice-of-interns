"""
Voice of Interns™ — Trainer Analytics Dashboard
Trainer-level comparison charts and detailed analytics from SQLite.
"""

import logging
import pandas as pd
import plotly.express as px
import streamlit as st

from database.db import get_connection

logger = logging.getLogger("voi.dashboard.trainer_analytics")


def _load_trainer_data() -> pd.DataFrame:
    """Load trainer-level aggregated data."""
    try:
        with get_connection() as conn:
            df = pd.read_sql_query(
                """SELECT
                    trainer_name,
                    COUNT(*) AS feedback_count,
                    ROUND(AVG(trainer_rating), 2) AS avg_trainer_rating,
                    ROUND(AVG(session_rating), 2) AS avg_session_rating,
                    ROUND(AVG(communication_rating), 2) AS avg_communication,
                    ROUND(AVG(practical_examples_rating), 2) AS avg_practical,
                    ROUND(AVG(doubt_clarification_rating), 2) AS avg_doubt,
                    ROUND(AVG(overall_satisfaction_rating), 2) AS avg_satisfaction
                FROM feedback_processed
                WHERE trainer_name IS NOT NULL AND trainer_name != ''
                GROUP BY trainer_name
                ORDER BY avg_satisfaction DESC""",
                conn,
            )
        return df
    except Exception as exc:
        logger.error("Failed to load trainer data: %s", exc)
        return pd.DataFrame()


def _load_trainer_sentiment() -> pd.DataFrame:
    """Load sentiment breakdown per trainer."""
    try:
        with get_connection() as conn:
            df = pd.read_sql_query(
                """SELECT
                    fp.trainer_name,
                    sr.sentiment,
                    COUNT(*) AS cnt
                FROM sentiment_results sr
                JOIN feedback_processed fp ON sr.processed_feedback_id = fp.id
                WHERE fp.trainer_name IS NOT NULL AND fp.trainer_name != ''
                GROUP BY fp.trainer_name, sr.sentiment
                ORDER BY fp.trainer_name""",
                conn,
            )
        return df
    except Exception as exc:
        logger.error("Failed to load trainer sentiment: %s", exc)
        return pd.DataFrame()


def render_trainer_analytics() -> None:
    """Render the Trainer Analytics page with live data."""
    st.markdown("# 👨‍🏫 Trainer Analytics")
    st.caption("Comparative analytics across all trainers.")

    df = _load_trainer_data()
    if df.empty:
        st.warning("No trainer data available. Upload and process feedback first.")
        return

    # ── KPI Cards ────────────────────────────────────────────────────
    kpi_cols = st.columns(4)
    kpi_items = [
        ("Total Trainers", str(len(df))),
        ("Best Rated", df.iloc[0]["trainer_name"] if len(df) > 0 else "—"),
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

    # ── Trainer Comparison Bar Chart ─────────────────────────────────
    st.markdown('<div class="section-header">📊 Trainer Rating Comparison</div>', unsafe_allow_html=True)

    rating_cols = ["avg_trainer_rating", "avg_session_rating", "avg_communication", "avg_practical", "avg_doubt", "avg_satisfaction"]
    melted = df.melt(
        id_vars=["trainer_name"],
        value_vars=rating_cols,
        var_name="Metric",
        value_name="Rating",
    )
    melted["Metric"] = melted["Metric"].str.replace("avg_", "").str.replace("_", " ").str.title()

    fig = px.bar(
        melted,
        x="trainer_name",
        y="Rating",
        color="Metric",
        barmode="group",
        labels={"trainer_name": "Trainer", "Rating": "Average Rating"},
        color_discrete_sequence=px.colors.qualitative.Set2,
    )
    fig.update_layout(margin=dict(t=30, b=30), height=400, xaxis_tickangle=-30)
    st.plotly_chart(fig, use_container_width=True)

    # ── Trainer Sentiment Chart ──────────────────────────────────────
    sentiment_df = _load_trainer_sentiment()
    if not sentiment_df.empty:
        st.markdown('<div class="section-header">🎯 Sentiment by Trainer</div>', unsafe_allow_html=True)
        color_map = {"positive": "#22c55e", "neutral": "#f59e0b", "negative": "#ef4444"}
        fig = px.bar(
            sentiment_df,
            x="trainer_name",
            y="cnt",
            color="sentiment",
            barmode="stack",
            labels={"trainer_name": "Trainer", "cnt": "Count", "sentiment": "Sentiment"},
            color_discrete_map=color_map,
        )
        fig.update_layout(margin=dict(t=30, b=30), height=350, xaxis_tickangle=-30)
        st.plotly_chart(fig, use_container_width=True)

    # ── Detailed Table ───────────────────────────────────────────────
    st.markdown('<div class="section-header">📋 Trainer Details</div>', unsafe_allow_html=True)
    st.dataframe(df, use_container_width=True, hide_index=True, height=300)
