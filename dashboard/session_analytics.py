"""
Voice of Interns™ — Session Analytics Dashboard
Session trend visualizations and session-level analytics from SQLite.
"""

import logging
import pandas as pd
import plotly.express as px
import streamlit as st

from database.db import get_connection

logger = logging.getLogger("voi.dashboard.session_analytics")


def _load_session_data() -> pd.DataFrame:
    """Load session-level aggregated data."""
    try:
        with get_connection() as conn:
            df = pd.read_sql_query(
                """SELECT
                    session_name,
                    session_date,
                    trainer_name,
                    COUNT(*) AS feedback_count,
                    ROUND(AVG(trainer_rating), 2) AS avg_trainer_rating,
                    ROUND(AVG(session_rating), 2) AS avg_session_rating,
                    ROUND(AVG(overall_satisfaction_rating), 2) AS avg_satisfaction
                FROM feedback_processed
                WHERE session_name IS NOT NULL AND session_name != ''
                GROUP BY session_name, session_date, trainer_name
                ORDER BY session_date DESC""",
                conn,
            )
        if "session_date" in df.columns:
            df["session_date"] = pd.to_datetime(df["session_date"], errors="coerce")
        return df
    except Exception as exc:
        logger.error("Failed to load session data: %s", exc)
        return pd.DataFrame()


def _load_session_trends() -> pd.DataFrame:
    """Load daily average ratings for trend chart."""
    try:
        with get_connection() as conn:
            df = pd.read_sql_query(
                """SELECT
                    session_date,
                    ROUND(AVG(session_rating), 2) AS avg_session_rating,
                    ROUND(AVG(overall_satisfaction_rating), 2) AS avg_satisfaction,
                    COUNT(*) AS feedback_count
                FROM feedback_processed
                WHERE session_date IS NOT NULL
                GROUP BY session_date
                ORDER BY session_date""",
                conn,
            )
        if "session_date" in df.columns:
            df["session_date"] = pd.to_datetime(df["session_date"], errors="coerce")
        return df
    except Exception as exc:
        logger.error("Failed to load session trends: %s", exc)
        return pd.DataFrame()


def render_session_analytics() -> None:
    """Render the Session Analytics page with live data."""
    st.markdown("# 📋 Session Analytics")
    st.caption("Session-level trends and performance metrics.")

    df = _load_session_data()
    if df.empty:
        st.warning("No session data available. Upload and process feedback first.")
        return

    # ── KPI Cards ────────────────────────────────────────────────────
    kpi_cols = st.columns(4)
    kpi_items = [
        ("Total Sessions", str(df["session_name"].nunique())),
        ("Avg Session Rating", str(round(df["avg_session_rating"].mean(), 2)) if not df["avg_session_rating"].isna().all() else "—"),
        ("Avg Satisfaction", str(round(df["avg_satisfaction"].mean(), 2)) if not df["avg_satisfaction"].isna().all() else "—"),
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

    # ── Session Trend Line Chart ─────────────────────────────────────
    trend_df = _load_session_trends()
    if not trend_df.empty and trend_df["session_date"].notna().any():
        st.markdown('<div class="section-header">📈 Session Rating Trends</div>', unsafe_allow_html=True)
        fig = px.line(
            trend_df,
            x="session_date",
            y=["avg_session_rating", "avg_satisfaction"],
            labels={"session_date": "Date", "value": "Average Rating", "variable": "Metric"},
            markers=True,
            color_discrete_sequence=["#3b82f6", "#8b5cf6"],
        )
        fig.update_layout(margin=dict(t=30, b=30), height=350, yaxis=dict(range=[0, 5.5]))
        st.plotly_chart(fig, use_container_width=True)

    # ── Session Comparison Bar Chart ─────────────────────────────────
    st.markdown('<div class="section-header">📊 Session Comparison</div>', unsafe_allow_html=True)
    fig = px.bar(
        df,
        x="session_name",
        y="avg_satisfaction",
        color="trainer_name",
        labels={"session_name": "Session", "avg_satisfaction": "Avg Satisfaction", "trainer_name": "Trainer"},
        color_discrete_sequence=px.colors.qualitative.Pastel,
    )
    fig.update_layout(margin=dict(t=30, b=30), height=350, xaxis_tickangle=-30)
    st.plotly_chart(fig, use_container_width=True)

    # ── Detailed Table ───────────────────────────────────────────────
    st.markdown('<div class="section-header">📋 Session Details</div>', unsafe_allow_html=True)
    display_df = df.copy()
    if "session_date" in display_df.columns:
        display_df["session_date"] = display_df["session_date"].dt.strftime("%Y-%m-%d").fillna("")
    st.dataframe(display_df, use_container_width=True, hide_index=True, height=300)
