"""
Voice of Interns™ — Feedback Intelligence Dashboard
Sentiment, complaint, suggestion, and topic analytics from SQLite.
"""

import logging
import pandas as pd
import plotly.express as px
import streamlit as st

from database.db import get_connection

logger = logging.getLogger("voi.dashboard.feedback_intelligence")


def _load_sentiment_data() -> pd.DataFrame:
    try:
        with get_connection() as conn:
            return pd.read_sql_query(
                "SELECT sentiment, COUNT(*) AS cnt FROM sentiment_results GROUP BY sentiment", conn
            )
    except Exception as exc:
        logger.error("Failed to load sentiment data: %s", exc)
        return pd.DataFrame()


def _load_complaint_data() -> pd.DataFrame:
    try:
        with get_connection() as conn:
            return pd.read_sql_query(
                """SELECT complaint_category, COUNT(*) AS cnt
                FROM complaints
                GROUP BY complaint_category
                ORDER BY cnt DESC""",
                conn,
            )
    except Exception as exc:
        logger.error("Failed to load complaint data: %s", exc)
        return pd.DataFrame()


def _load_suggestion_data() -> pd.DataFrame:
    try:
        with get_connection() as conn:
            return pd.read_sql_query(
                """SELECT normalized_suggestion, COUNT(*) AS cnt
                FROM suggestions
                GROUP BY normalized_suggestion
                ORDER BY cnt DESC
                LIMIT 20""",
                conn,
            )
    except Exception as exc:
        logger.error("Failed to load suggestion data: %s", exc)
        return pd.DataFrame()


def _load_topic_data() -> pd.DataFrame:
    try:
        with get_connection() as conn:
            return pd.read_sql_query(
                """SELECT normalized_topic, COUNT(*) AS cnt
                FROM topic_requests
                GROUP BY normalized_topic
                ORDER BY cnt DESC
                LIMIT 20""",
                conn,
            )
    except Exception as exc:
        logger.error("Failed to load topic data: %s", exc)
        return pd.DataFrame()


def _load_kpi_counts() -> dict:
    try:
        with get_connection() as conn:
            counts = {}
            for table, key in [
                ("sentiment_results", "sentiments"),
                ("complaints", "complaints"),
                ("suggestions", "suggestions"),
                ("topic_requests", "topics"),
            ]:
                counts[key] = pd.read_sql_query(
                    f"SELECT COUNT(*) AS cnt FROM {table}", conn
                ).iloc[0]["cnt"]
            return counts
    except Exception as exc:
        logger.error("Failed to load KPI counts: %s", exc)
        return {"sentiments": 0, "complaints": 0, "suggestions": 0, "topics": 0}


def render_feedback_intelligence() -> None:
    """Render the Feedback Intelligence page with live analytics."""
    st.markdown("# 🧠 Feedback Intelligence")
    st.caption("Sentiment analysis, complaint detection, suggestion extraction, and topic discovery.")

    counts = _load_kpi_counts()
    total = sum(counts.values())
    if total == 0:
        st.warning("No analytics data available. Upload and process feedback first.")
        return

    # ── KPI Cards ────────────────────────────────────────────────────
    kpi_cols = st.columns(4)
    kpi_items = [
        ("Sentiment Results", f"{counts['sentiments']:,}"),
        ("Complaints Detected", f"{counts['complaints']:,}"),
        ("Suggestions Extracted", f"{counts['suggestions']:,}"),
        ("Topics Identified", f"{counts['topics']:,}"),
    ]
    for col, (label, value) in zip(kpi_cols, kpi_items):
        with col:
            st.markdown(
                f'<div class="kpi-card"><div class="kpi-value">{value}</div>'
                f'<div class="kpi-label">{label}</div></div>',
                unsafe_allow_html=True,
            )

    st.markdown("")

    # ── Row 1: Sentiment + Complaints ────────────────────────────────
    chart_cols = st.columns(2)

    # Sentiment Pie
    sentiment_df = _load_sentiment_data()
    if not sentiment_df.empty:
        with chart_cols[0]:
            st.markdown('<div class="section-header">🎯 Sentiment Distribution</div>', unsafe_allow_html=True)
            color_map = {"positive": "#22c55e", "neutral": "#f59e0b", "negative": "#ef4444"}
            fig = px.pie(
                sentiment_df, names="sentiment", values="cnt",
                color="sentiment", color_discrete_map=color_map, hole=0.4,
            )
            fig.update_layout(margin=dict(t=20, b=20, l=20, r=20), height=350)
            st.plotly_chart(fig, use_container_width=True)

    # Complaint Frequency
    complaint_df = _load_complaint_data()
    if not complaint_df.empty:
        with chart_cols[1]:
            st.markdown('<div class="section-header">⚠️ Complaint Frequency</div>', unsafe_allow_html=True)
            fig = px.bar(
                complaint_df, x="cnt", y="complaint_category",
                orientation="h",
                labels={"complaint_category": "Category", "cnt": "Count"},
                color="cnt", color_continuous_scale="Reds",
            )
            fig.update_layout(
                margin=dict(t=20, b=20, l=20, r=20), height=350,
                showlegend=False, yaxis=dict(autorange="reversed"),
            )
            st.plotly_chart(fig, use_container_width=True)
    elif complaint_df.empty and counts["complaints"] == 0:
        with chart_cols[1]:
            st.markdown('<div class="section-header">⚠️ Complaint Frequency</div>', unsafe_allow_html=True)
            st.info("No complaints detected in the uploaded feedback.")

    # ── Row 2: Suggestions + Topics ──────────────────────────────────
    chart_cols2 = st.columns(2)

    # Suggestion Frequency
    suggestion_df = _load_suggestion_data()
    if not suggestion_df.empty:
        with chart_cols2[0]:
            st.markdown('<div class="section-header">💡 Top Suggestions</div>', unsafe_allow_html=True)
            fig = px.bar(
                suggestion_df, x="cnt", y="normalized_suggestion",
                orientation="h",
                labels={"normalized_suggestion": "Suggestion", "cnt": "Count"},
                color="cnt", color_continuous_scale="Blues",
            )
            fig.update_layout(
                margin=dict(t=20, b=20, l=20, r=20), height=350,
                showlegend=False, yaxis=dict(autorange="reversed"),
            )
            st.plotly_chart(fig, use_container_width=True)
    else:
        with chart_cols2[0]:
            st.markdown('<div class="section-header">💡 Top Suggestions</div>', unsafe_allow_html=True)
            st.info("No suggestions extracted yet.")

    # Topic Distribution
    topic_df = _load_topic_data()
    if not topic_df.empty:
        with chart_cols2[1]:
            st.markdown('<div class="section-header">📚 Topic Distribution</div>', unsafe_allow_html=True)
            fig = px.bar(
                topic_df, x="cnt", y="normalized_topic",
                orientation="h",
                labels={"normalized_topic": "Topic", "cnt": "Count"},
                color="cnt", color_continuous_scale="Purples",
            )
            fig.update_layout(
                margin=dict(t=20, b=20, l=20, r=20), height=350,
                showlegend=False, yaxis=dict(autorange="reversed"),
            )
            st.plotly_chart(fig, use_container_width=True)
    else:
        with chart_cols2[1]:
            st.markdown('<div class="section-header">📚 Topic Distribution</div>', unsafe_allow_html=True)
            st.info("No topics extracted yet.")
