"""
Voice of Interns™ — Executive Overview Dashboard
Live KPI cards and summary charts from SQLite data.
"""

import logging
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from database.db import get_connection

logger = logging.getLogger("voi.dashboard.executive_overview")


def _load_overview_data() -> dict:
    """Query SQLite for executive-level KPIs."""
    stats = {}
    try:
        with get_connection() as conn:
            # Total feedback count
            stats["total_feedback"] = pd.read_sql_query(
                "SELECT COUNT(*) AS cnt FROM feedback_processed", conn
            ).iloc[0]["cnt"]

            # Average ratings
            ratings_df = pd.read_sql_query(
                """SELECT
                    AVG(trainer_rating) AS avg_trainer,
                    AVG(session_rating) AS avg_session,
                    AVG(communication_rating) AS avg_communication,
                    AVG(practical_examples_rating) AS avg_practical,
                    AVG(doubt_clarification_rating) AS avg_doubt,
                    AVG(overall_satisfaction_rating) AS avg_satisfaction
                FROM feedback_processed""",
                conn,
            )
            for col in ratings_df.columns:
                val = ratings_df.iloc[0][col]
                stats[col] = round(val, 2) if pd.notna(val) else None

            # Sentiment breakdown
            sentiment_df = pd.read_sql_query(
                """SELECT sentiment, COUNT(*) AS cnt
                FROM sentiment_results
                GROUP BY sentiment""",
                conn,
            )
            stats["sentiment_df"] = sentiment_df

            # Unique counts
            stats["unique_trainers"] = pd.read_sql_query(
                "SELECT COUNT(DISTINCT trainer_name) AS cnt FROM feedback_processed", conn
            ).iloc[0]["cnt"]
            stats["unique_batches"] = pd.read_sql_query(
                "SELECT COUNT(DISTINCT batch) AS cnt FROM feedback_processed", conn
            ).iloc[0]["cnt"]
            stats["unique_sessions"] = pd.read_sql_query(
                "SELECT COUNT(DISTINCT session_name) AS cnt FROM feedback_processed", conn
            ).iloc[0]["cnt"]

            # Rating distribution
            stats["rating_dist_df"] = pd.read_sql_query(
                """SELECT overall_satisfaction_rating AS rating, COUNT(*) AS cnt
                FROM feedback_processed
                WHERE overall_satisfaction_rating IS NOT NULL
                GROUP BY overall_satisfaction_rating
                ORDER BY overall_satisfaction_rating""",
                conn,
            )

            # Complaints count
            stats["total_complaints"] = pd.read_sql_query(
                "SELECT COUNT(*) AS cnt FROM complaints", conn
            ).iloc[0]["cnt"]

            # Suggestions count
            stats["total_suggestions"] = pd.read_sql_query(
                "SELECT COUNT(*) AS cnt FROM suggestions", conn
            ).iloc[0]["cnt"]

    except Exception as exc:
        logger.error("Failed to load overview data: %s", exc)
    return stats


def render_executive_overview() -> None:
    """Render the Executive Overview page with live SQLite data."""
    st.markdown("# 🏠 Executive Overview")
    st.caption("Real-time analytics from processed feedback data.")

    stats = _load_overview_data()

    if not stats or stats.get("total_feedback", 0) == 0:
        st.warning(
            "No processed feedback found. Upload and process a CSV via **📥 Upload Data** first."
        )
        return

    # ── KPI Row 1 ────────────────────────────────────────────────────
    kpi_cols = st.columns(5)
    kpi_data = [
        ("Total Feedback", f"{stats['total_feedback']:,}"),
        ("Avg Session Rating", f"{stats.get('avg_session', '—') or '—'}"),
        ("Avg Trainer Rating", f"{stats.get('avg_trainer', '—') or '—'}"),
        ("Overall Satisfaction", f"{stats.get('avg_satisfaction', '—') or '—'}"),
        ("Unique Trainers", f"{stats.get('unique_trainers', 0)}"),
    ]
    for col, (label, value) in zip(kpi_cols, kpi_data):
        with col:
            st.markdown(
                f'<div class="kpi-card"><div class="kpi-value">{value}</div>'
                f'<div class="kpi-label">{label}</div></div>',
                unsafe_allow_html=True,
            )

    # ── KPI Row 2 ────────────────────────────────────────────────────
    kpi_cols2 = st.columns(5)
    kpi_data2 = [
        ("Avg Communication", f"{stats.get('avg_communication', '—') or '—'}"),
        ("Avg Practical", f"{stats.get('avg_practical', '—') or '—'}"),
        ("Avg Doubt Clarif.", f"{stats.get('avg_doubt', '—') or '—'}"),
        ("Total Complaints", f"{stats.get('total_complaints', 0)}"),
        ("Total Suggestions", f"{stats.get('total_suggestions', 0)}"),
    ]
    for col, (label, value) in zip(kpi_cols2, kpi_data2):
        with col:
            st.markdown(
                f'<div class="kpi-card"><div class="kpi-value">{value}</div>'
                f'<div class="kpi-label">{label}</div></div>',
                unsafe_allow_html=True,
            )

    st.markdown("")

    # ── Charts Row ───────────────────────────────────────────────────
    chart_cols = st.columns(2)

    # Sentiment Pie Chart
    sentiment_df = stats.get("sentiment_df", pd.DataFrame())
    if not sentiment_df.empty:
        with chart_cols[0]:
            st.markdown('<div class="section-header">🎯 Sentiment Distribution</div>', unsafe_allow_html=True)
            color_map = {"positive": "#22c55e", "neutral": "#f59e0b", "negative": "#ef4444"}
            fig = px.pie(
                sentiment_df,
                names="sentiment",
                values="cnt",
                color="sentiment",
                color_discrete_map=color_map,
                hole=0.4,
            )
            fig.update_layout(margin=dict(t=20, b=20, l=20, r=20), height=350)
            st.plotly_chart(fig, use_container_width=True)

    # Rating Histogram
    rating_df = stats.get("rating_dist_df", pd.DataFrame())
    if not rating_df.empty:
        with chart_cols[1]:
            st.markdown('<div class="section-header">📊 Rating Distribution</div>', unsafe_allow_html=True)
            fig = px.bar(
                rating_df,
                x="rating",
                y="cnt",
                labels={"rating": "Overall Satisfaction Rating", "cnt": "Count"},
                color="rating",
                color_continuous_scale="Blues",
            )
            fig.update_layout(
                margin=dict(t=20, b=20, l=20, r=20),
                height=350,
                showlegend=False,
                xaxis=dict(dtick=1),
            )
            st.plotly_chart(fig, use_container_width=True)
