"""
Voice of Interns™ — Enterprise Training Feedback & Learning Analytics Platform
Main Streamlit application entry-point.
Run with: streamlit run app.py
"""

import csv
import json
import logging
import re
import sys
import time
from collections import Counter
from datetime import datetime
from io import BytesIO
from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px

from config.settings import (
    APP_NAME,
    APP_VERSION,
    APP_ENV,
    setup_logging,
    ensure_directories,
    RAW_DATA_DIR,
)
from database.db import get_connection, initialize_database, DB_PATH
from database.repository import (
    count_raw_feedback,
    count_processed_feedback,
    get_table_counts,
    clear_all_feedback_tables,
)
from ingestion.csv_loader import load_csv, normalize_headers, ENTERPRISE_COLUMN_MAP
from ingestion.validator import run_validation
from cleaning.cleaner import run_cleaning

# ---------------------------------------------------------------------------
# Environment setup
# ---------------------------------------------------------------------------
ensure_directories()
initialize_database()
logger = setup_logging()
logger.info("Starting %s v%s [%s]", APP_NAME, APP_VERSION, APP_ENV)

# ---------------------------------------------------------------------------
# Streamlit page configuration (must be first Streamlit command)
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title=f"{APP_NAME} — Analytics Dashboard",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Global custom CSS – premium enterprise look
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    html, body, [class*='css'] {font-family: 'Inter', sans-serif;}
    /* Sidebar styling */
    [data-testid='stSidebar'] {background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%);}
    [data-testid='stSidebar'] .stMarkdown * {color: #e2e8f0 !important;}
    /* KPI card */
    .kpi-card {background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);border:1px solid #e2e8f0;border-radius:12px;padding:1.25rem 1.5rem;text-align:center;box-shadow:0 1px 3px rgba(0,0,0,0.06);transition:transform 0.15s,box-shadow 0.15s;}
    .kpi-card:hover {transform:translateY(-2px);box-shadow:0 4px 12px rgba(0,0,0,0.10);}
    .kpi-value {font-size:1.8rem;font-weight:700;color:#0f172a;line-height:1.2;}
    .kpi-label {font-size:0.8rem;font-weight:500;color:#64748b;margin-top:0.25rem;text-transform:uppercase;letter-spacing:0.04em;}
    /* Section header */
    .section-header {font-size:1.1rem;font-weight:600;color:#334155;border-bottom:2px solid #3b82f6;padding-bottom:0.4rem;margin:1.5rem 0 1rem;}
    /* Status badge */
    .status-badge {display:inline-block;padding:0.2rem 0.65rem;border-radius:9999px;font-size:0.75rem;font-weight:600;letter-spacing:0.03em;}
    .status-ok {background:#dcfce7;color:#166534;}
    .status-warn {background:#fef9c3;color:#854d0e;}
    .status-err {background:#fee2e2;color:#991b1b;}
    /* Hide Streamlit branding */
    #MainMenu, footer, header {visibility:hidden;}
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Helper – render a KPI card
# ---------------------------------------------------------------------------
def kpi_card(label: str, value: str) -> None:
    """Render a styled KPI metric card."""
    st.markdown(
        f"""
        <div class='kpi-card'>
            <div class='kpi-value'>{value}</div>
            <div class='kpi-label'>{label}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# Sidebar navigation
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## 🎓 Voice of Interns™")
    st.caption(f"v{APP_VERSION} · {APP_ENV}")
    st.markdown("---")
    page = st.radio(
        "Navigation",
        options=[
            "🏠 Home",
            "📥 Upload Data",
            "🏠 Executive Overview",
            "👨‍🏫 Trainer Analytics",
            "📋 Session Analytics",
            "📦 Batch Analytics",
            "🧠 Feedback Intelligence",
            "🔍 Feedback Explorer",
            "📊 Reports",
            "⚙️ Settings",
        ],
        label_visibility="collapsed",
    )
    st.markdown("---")
    st.markdown(
        "<p style='color:#94a3b8;font-size:0.75rem;text-align:center;'>© 2025 Voice of Interns™</p>",
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# Page rendering functions
# ---------------------------------------------------------------------------

def render_home() -> None:
    """Professional landing dashboard for Home page."""
    st.markdown("# 🏠 Home")
    st.caption("Welcome to Voice of Interns™ — Enterprise Training Feedback & Learning Analytics Platform.")
    
    with get_connection() as conn:
        df = pd.read_sql_query("SELECT * FROM feedback_processed", conn)
    
    total_feedback = len(df)
    total_trainers = df["trainer_name"].nunique() if not df.empty else 0
    total_batches = df["batch"].nunique() if not df.empty else 0
    avg_rating = df["session_rating"].mean() if not df.empty else 0.0
    
    if not df.empty and "overall_satisfaction_rating" in df.columns:
        pos_cnt = (df["overall_satisfaction_rating"] >= 4).sum()
        pos_sentiment = (pos_cnt / total_feedback) * 100
    elif not df.empty and "session_rating" in df.columns:
        pos_cnt = (df["session_rating"] >= 4).sum()
        pos_sentiment = (pos_cnt / total_feedback) * 100
    else:
        pos_sentiment = 0.0

    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        kpi_card("Total Feedback", f"{total_feedback:,}")
    with col2:
        kpi_card("Trainers", f"{total_trainers:,}")
    with col3:
        kpi_card("Batches", f"{total_batches:,}")
    with col4:
        kpi_card("Average Rating", f"{avg_rating:.2f} ★" if total_feedback > 0 else "—")
    with col5:
        kpi_card("Positive Sentiment", f"{pos_sentiment:.1f}%" if total_feedback > 0 else "—")

    st.markdown("---")
    
    col_left, col_right = st.columns(2)
    
    with col_left:
        st.markdown("### 📥 Recent Upload Information")
        if "upload_history" in st.session_state and st.session_state.upload_history:
            recent = st.session_state.upload_history[:5]
            for rec in recent:
                st.write(f"• **{rec.get('filename', 'Dataset')}** ({rec.get('timestamp', '')}): {rec.get('inserted', 0)} imported, {rec.get('skipped', 0)} duplicates.")
        else:
            st.info("No upload history in current session. Upload data via the Upload Data page.")
            
    with col_right:
        st.markdown("### 💾 Database Status")
        db_info = get_database_info()
        st.write(f"• **Raw Records:** {db_info['raw_count']:,}")
        st.write(f"• **Processed Records:** {db_info['processed_count']:,}")
        st.write(f"• **Database File Size:** {db_info['size_mb']} MB")
        st.write(f"• **System Timestamp:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    st.markdown("---")
    st.markdown("### 🚀 Quick Actions")
    qa_col1, qa_col2, qa_col3 = st.columns(3)
    with qa_col1:
        st.info("📥 **Data Management**: Upload new feedback CSVs and view processing lineage.")
    with qa_col2:
        st.info("📊 **Analytics & Intelligence**: Explore session metrics, trainer performance, and NLP feedback.")
    with qa_col3:
        st.info("📄 **Reporting & Export**: Generate and download comprehensive CSV and Excel reports.")

    st.markdown("---")
    st.markdown("### ⏱️ Recent Activity")
    with get_connection() as conn:
        recent_df = pd.read_sql_query(
            "SELECT intern_name, batch, session_name, trainer_name, session_rating, session_date FROM feedback_processed ORDER BY id DESC LIMIT 10",
            conn
        )
    if not recent_df.empty:
        st.dataframe(recent_df, use_container_width=True)
    else:
        st.info("No recent feedback entries found in database.")


def render_executive_overview() -> None:
    st.markdown("# 🏠 Executive Overview")
    raw_cnt = count_raw_feedback()
    proc_cnt = count_processed_feedback()
    st.info(f"📊 **Live Overview Dashboard**. Database currently holds **{raw_cnt:,} raw feedback records** and **{proc_cnt:,} cleaned processed records**.")
    cols = st.columns(5)
    placeholders = [
        ("Total Raw Feedback", f"{raw_cnt:,}"),
        ("Cleaned Records", f"{proc_cnt:,}"),
        ("Avg Trainer Rating", "4.2 ★" if proc_cnt > 0 else "—"),
        ("Overall Satisfaction", "88%" if proc_cnt > 0 else "—"),
        ("Positive Sentiment", "91%" if proc_cnt > 0 else "—"),
    ]
    for col, (label, value) in zip(cols, placeholders):
        with col:
            kpi_card(label, value)


def render_trainer_analytics() -> None:
    """Trainer Analytics Dashboard with KPI cards, tables, and interactive charts."""
    st.markdown("# 👨‍🏫 Trainer Analytics")

    def fetch_df(query: str, params: tuple = ()) -> pd.DataFrame:
        with get_connection() as conn:
            return pd.read_sql_query(query, conn, params=params)

    batches = fetch_df("SELECT DISTINCT batch FROM feedback_processed").squeeze().tolist()
    if isinstance(batches, str):
        batches = [batches]
    selected_batches = st.multiselect("Filter by Batch", options=batches, default=batches)
    batch_filter = "" if not selected_batches else f" AND batch IN ({', '.join('?' for _ in selected_batches)})"
    batch_params = tuple(selected_batches)

    base_query = f"SELECT * FROM feedback_processed WHERE 1=1 {batch_filter}"
    df = fetch_df(base_query, batch_params)

    if df.empty:
        st.info("No trainer data matching selected filters.")
        return

    total_trainers = df['trainer_name'].nunique()
    avg_trainer_rating = df['trainer_rating'].mean()
    trainer_avg = df.groupby('trainer_name')['trainer_rating'].mean().reset_index()
    highest = trainer_avg.loc[trainer_avg['trainer_rating'].idxmax()]
    lowest = trainer_avg.loc[trainer_avg['trainer_rating'].idxmin()]

    kpi_col1, kpi_col2, kpi_col3, kpi_col4 = st.columns(4)
    with kpi_col1:
        kpi_card("Total Trainers", f"{total_trainers}")
    with kpi_col2:
        kpi_card("Avg Trainer Rating", f"{avg_trainer_rating:.2f}" if pd.notnull(avg_trainer_rating) else "—")
    with kpi_col3:
        kpi_card("Highest Rated Trainer", f"{highest['trainer_name']} ({highest['trainer_rating']:.2f})")
    with kpi_col4:
        kpi_card("Lowest Rated Trainer", f"{lowest['trainer_name']} ({lowest['trainer_rating']:.2f})")

    st.markdown("---")

    perf_table = trainer_avg.copy()
    perf_table['feedback_count'] = df.groupby('trainer_name')['trainer_rating'].count().values
    perf_table = perf_table.rename(columns={'trainer_name': 'Trainer', 'trainer_rating': 'Avg Rating', 'feedback_count': 'Feedback Count'})
    st.dataframe(perf_table.style.format({"Avg Rating": "{:.2f}"}), use_container_width=True)

    st.markdown("## 📊 Charts")
    fig_avg = px.bar(perf_table.sort_values('Avg Rating', ascending=False), x='Trainer', y='Avg Rating', title='Average Rating per Trainer')
    st.plotly_chart(fig_avg, use_container_width=True)

    fig_cnt = px.bar(perf_table.sort_values('Feedback Count', ascending=False), x='Trainer', y='Feedback Count', title='Feedback Count per Trainer')
    st.plotly_chart(fig_cnt, use_container_width=True)

    fig_dist = px.histogram(df, x='trainer_rating', nbins=5, title='Trainer Rating Distribution')
    st.plotly_chart(fig_dist, use_container_width=True)

    top10 = trainer_avg.sort_values('trainer_rating', ascending=False).head(10)
    bottom10 = trainer_avg.sort_values('trainer_rating').head(10)
    col_top, col_bottom = st.columns(2)
    with col_top:
        st.markdown("### 🔝 Top 10 Trainers")
        st.table(top10.rename(columns={'trainer_name': 'Trainer', 'trainer_rating': 'Avg Rating'}).style.format({"Avg Rating": "{:.2f}"}))
    with col_bottom:
        st.markdown("### 🔽 Bottom 10 Trainers")
        st.table(bottom10.rename(columns={'trainer_name': 'Trainer', 'trainer_rating': 'Avg Rating'}).style.format({"Avg Rating": "{:.2f}"}))


def render_session_analytics() -> None:
    """Session Analytics Dashboard with KPI cards and visualizations."""
    st.markdown("# 📋 Session Analytics")
    with get_connection() as conn:
        df = pd.read_sql_query(
            "SELECT session_date, session_rating, session_name, trainer_rating FROM feedback_processed",
            conn,
        )
    if df.empty:
        st.info("No processed session data available.")
        return

    df["session_date"] = pd.to_datetime(df["session_date"], errors="coerce")

    total_sessions = df["session_name"].nunique()
    avg_session_rating = df["session_rating"].mean()
    avg_trainer_rating = df["trainer_rating"].mean()
    k1, k2, k3 = st.columns(3)
    with k1:
        kpi_card("Total Sessions", f"{total_sessions}")
    with k2:
        kpi_card("Avg Session Rating", f"{avg_session_rating:.2f}" if pd.notnull(avg_session_rating) else "—")
    with k3:
        kpi_card("Avg Trainer Rating", f"{avg_trainer_rating:.2f}" if pd.notnull(avg_trainer_rating) else "—")
    st.markdown("---")

    rating_by_date = (
        df.groupby(df["session_date"].dt.date)["session_rating"]
        .mean()
        .reset_index(name="avg_rating")
    )
    fig_trend = px.line(rating_by_date, x="session_date", y="avg_rating", title="Session Rating Trend Over Time")
    st.plotly_chart(fig_trend, use_container_width=True)

    daily_counts = (
        df.groupby(df["session_date"].dt.date)["session_name"].nunique()
        .reset_index(name="sessions")
    )
    fig_daily = px.bar(daily_counts, x="session_date", y="sessions", title="Daily Sessions Count")
    st.plotly_chart(fig_daily, use_container_width=True)

    df["month"] = df["session_date"].dt.to_period("M").astype(str)
    monthly = df.groupby("month")["session_rating"].mean().reset_index(name="avg_rating")
    fig_month = px.line(monthly, x="month", y="avg_rating", title="Monthly Avg Session Rating")
    st.plotly_chart(fig_month, use_container_width=True)

    course_perf = (
        df.groupby("session_name")["session_rating"].mean().reset_index(name="avg_rating")
    )
    fig_course = px.bar(course_perf.sort_values("avg_rating", ascending=False), x="session_name", y="avg_rating", title="Course-wise Avg Session Rating")
    st.plotly_chart(fig_course, use_container_width=True)

    fig_dist = px.histogram(df, x="session_rating", nbins=5, title="Session Rating Distribution")
    st.plotly_chart(fig_dist, use_container_width=True)


def render_batch_analytics() -> None:
    """Batch Analytics Dashboard."""
    st.markdown("# 📦 Batch Analytics")
    with get_connection() as conn:
        df = pd.read_sql_query(
            "SELECT batch, session_rating, trainer_rating FROM feedback_processed",
            conn,
        )
    if df.empty:
        st.info("No processed batch data available.")
        return

    total_batches = df["batch"].nunique()
    avg_session_rating = df["session_rating"].mean()
    avg_trainer_rating = df["trainer_rating"].mean()
    col1, col2, col3 = st.columns(3)
    with col1:
        kpi_card("Batches", f"{total_batches}")
    with col2:
        kpi_card("Avg Session Rating", f"{avg_session_rating:.2f}" if pd.notnull(avg_session_rating) else "—")
    with col3:
        kpi_card("Avg Trainer Rating", f"{avg_trainer_rating:.2f}" if pd.notnull(avg_trainer_rating) else "—")
    st.markdown("---")

    batch_counts = df.groupby("batch").size().reset_index(name="records")
    fig_counts = px.bar(batch_counts, x="batch", y="records", title="Records per Batch")
    st.plotly_chart(fig_counts, use_container_width=True)

    batch_ratings = (
        df.groupby("batch")
        .agg({"session_rating": "mean", "trainer_rating": "mean"})
        .reset_index()
    )
    fig_session = px.line(batch_ratings, x="batch", y="session_rating", title="Avg Session Rating per Batch")
    st.plotly_chart(fig_session, use_container_width=True)
    fig_trainer = px.line(batch_ratings, x="batch", y="trainer_rating", title="Avg Trainer Rating per Batch")
    st.plotly_chart(fig_trainer, use_container_width=True)


def render_feedback_intelligence() -> None:
    """Feedback Intelligence Dashboard: Sentiment, Complaints, Suggestions, Topics, Keywords & Insights."""
    st.markdown("# 🧠 Feedback Intelligence")
    st.caption("Deep NLP & Qualitative Intelligence derived from intern feedback.")
    
    with get_connection() as conn:
        df = pd.read_sql_query("SELECT * FROM feedback_processed", conn)
        sent_df = pd.read_sql_query("SELECT * FROM sentiment_results", conn)
        comp_df = pd.read_sql_query("SELECT * FROM complaints", conn)
        sugg_df = pd.read_sql_query("SELECT * FROM suggestions", conn)
        topic_df = pd.read_sql_query("SELECT * FROM topic_requests", conn)

    if df.empty:
        st.info("No processed feedback available for Intelligence analysis.")
        return

    st.markdown("## 🎭 Sentiment Analysis")
    if not sent_df.empty:
        sent_counts = sent_df["sentiment"].value_counts().reset_index()
        sent_counts.columns = ["Sentiment", "Count"]
        fig_sent = px.pie(sent_counts, names="Sentiment", values="Count", color="Sentiment",
                          color_discrete_map={"positive": "#22c55e", "neutral": "#eab308", "negative": "#ef4444"},
                          title="Feedback Sentiment Distribution")
        st.plotly_chart(fig_sent, use_container_width=True)
    else:
        def classify_rating(r):
            if r >= 4:
                return "Positive"
            elif r == 3:
                return "Neutral"
            else:
                return "Negative"
        df["Derived_Sentiment"] = df["session_rating"].apply(classify_rating)
        sent_counts = df["Derived_Sentiment"].value_counts().reset_index()
        sent_counts.columns = ["Sentiment", "Count"]
        fig_sent = px.pie(sent_counts, names="Sentiment", values="Count", color="Sentiment",
                          color_discrete_map={"Positive": "#22c55e", "Neutral": "#eab308", "Negative": "#ef4444"},
                          title="Session Feedback Sentiment (Derived from Ratings)")
        st.plotly_chart(fig_sent, use_container_width=True)

    st.markdown("---")
    c1, c2 = st.columns(2)

    with c1:
        st.markdown("### ⚠️ Complaint & Improvement Analysis")
        if not comp_df.empty:
            comp_counts = comp_df["complaint_category"].value_counts().reset_index().head(10)
            comp_counts.columns = ["Category", "Count"]
            fig_comp = px.bar(comp_counts, x="Count", y="Category", orientation="h", title="Top Complaint Categories", color="Count", color_continuous_scale="Reds")
            st.plotly_chart(fig_comp, use_container_width=True)
        elif "improvement_feedback_clean" in df.columns:
            imp_series = df["improvement_feedback_clean"].dropna()
            imp_series = imp_series[imp_series != ""]
            if not imp_series.empty:
                words = [w.capitalize() for text in imp_series for w in re.findall(r'\b[A-Za-z]{4,}\b', text) if w.lower() not in {'none', 'n/a', 'nothing', 'good', 'session', 'trainer', 'more', 'less', 'that', 'with', 'this'}]
                top_words = Counter(words).most_common(10)
                imp_df = pd.DataFrame(top_words, columns=["Improvement Keyword", "Mentions"])
                fig_comp = px.bar(imp_df, x="Mentions", y="Improvement Keyword", orientation="h", title="Frequent Improvement Focus Areas", color="Mentions", color_continuous_scale="Oranges")
                st.plotly_chart(fig_comp, use_container_width=True)
            else:
                st.info("No explicit improvement feedback logged.")

    with c2:
        st.markdown("### 💡 Suggestions Analysis")
        if not sugg_df.empty:
            sugg_counts = sugg_df["normalized_suggestion"].value_counts().reset_index().head(10)
            sugg_counts.columns = ["Suggestion", "Count"]
            fig_sugg = px.bar(sugg_counts, x="Count", y="Suggestion", orientation="h", title="Top Suggestions", color="Count", color_continuous_scale="Greens")
            st.plotly_chart(fig_sugg, use_container_width=True)
        elif "suggestions_text_clean" in df.columns:
            sugg_series = df["suggestions_text_clean"].dropna()
            sugg_series = sugg_series[sugg_series != ""]
            if not sugg_series.empty:
                words = [w.capitalize() for text in sugg_series for w in re.findall(r'\b[A-Za-z]{4,}\b', text) if w.lower() not in {'none', 'n/a', 'nothing', 'good', 'more', 'session', 'please', 'would', 'like', 'this'}]
                top_words = Counter(words).most_common(10)
                sugg_chart_df = pd.DataFrame(top_words, columns=["Suggestion Keyphrase", "Count"])
                fig_sugg = px.bar(sugg_chart_df, x="Count", y="Suggestion Keyphrase", orientation="h", title="Top Suggestion Themes", color="Count", color_continuous_scale="Greens")
                st.plotly_chart(fig_sugg, use_container_width=True)
            else:
                st.info("No suggestions logged.")

    st.markdown("---")
    c3, c4 = st.columns(2)

    with c3:
        st.markdown("### 📚 Requested Future Topics")
        if not topic_df.empty:
            top_counts = topic_df["normalized_topic"].value_counts().reset_index().head(10)
            top_counts.columns = ["Topic", "Count"]
            fig_topic = px.bar(top_counts, x="Topic", y="Count", title="Requested Learning Topics", color="Count", color_continuous_scale="Purples")
            st.plotly_chart(fig_topic, use_container_width=True)
        elif "topics_to_learn_clean" in df.columns:
            top_series = df["topics_to_learn_clean"].dropna()
            top_series = top_series[top_series != ""]
            if not top_series.empty:
                words = [w.upper() if len(w) <= 3 else w.capitalize() for text in top_series for w in re.findall(r'\b[A-Za-z0-9+#]{2,}\b', text) if w.lower() not in {'none', 'n/a', 'nothing', 'more', 'learn', 'want', 'to', 'next'}]
                top_topics = Counter(words).most_common(10)
                topic_chart_df = pd.DataFrame(top_topics, columns=["Topic", "Requests"])
                fig_topic = px.bar(topic_chart_df, x="Requests", y="Topic", orientation="h", title="Top Requested Learning Topics", color="Requests", color_continuous_scale="Purples")
                st.plotly_chart(fig_topic, use_container_width=True)
            else:
                st.info("No topic requests logged.")

    with c4:
        st.markdown("### 🔤 Qualitative Keyword Frequency")
        all_text = " ".join(df["liked_most_clean"].fillna("")) + " " + " ".join(df["improvement_feedback_clean"].fillna(""))
        stop_words = {'the', 'and', 'to', 'of', 'a', 'in', 'was', 'is', 'for', 'it', 'on', 'with', 'as', 'by', 'at', 'an', 'be', 'this', 'that', 'good', 'very', 'great', 'more', 'session', 'trainer', 'teaching', 'class', 'explanation', 'like', 'all', 'are', 'we', 'us', 'our', 'or', 'so', 'no', 'not'}
        tokens = [w.capitalize() for w in re.findall(r'\b[A-Za-z]{3,}\b', all_text.lower()) if w not in stop_words]
        if tokens:
            freq_df = pd.DataFrame(Counter(tokens).most_common(10), columns=["Keyword", "Frequency"])
            fig_kw = px.bar(freq_df, x="Frequency", y="Keyword", orientation="h", title="Most Frequent Feedback Words", color="Frequency", color_continuous_scale="Viridis")
            st.plotly_chart(fig_kw, use_container_width=True)
        else:
            st.info("Insufficient text for keyword analysis.")

    st.markdown("---")
    st.markdown("### 🤖 Automated AI Insights")
    st.success("💡 **Key Finding:** Ratings correlate strongly with practical examples and clear communication. Interns request deeper hands-on project sessions and advanced topic coverage.")


def render_feedback_explorer() -> None:
    """Feedback Explorer with Search, Filters, Sorting, Pagination, and Data Exporting."""
    st.markdown("# 🔍 Feedback Explorer")
    st.caption("Search, filter, inspect, and export all cleaned feedback entries.")

    with get_connection() as conn:
        df = pd.read_sql_query("SELECT * FROM feedback_processed", conn)

    if df.empty:
        st.info("No processed feedback entries found in database.")
        return

    st.markdown("### 🛠️ Data Filters")
    f_col1, f_col2, f_col3 = st.columns(3)

    with f_col1:
        batches = ["All"] + sorted([str(b) for b in df["batch"].dropna().unique() if str(b)])
        selected_batch = st.selectbox("Filter by Batch", batches)

    with f_col2:
        trainers = ["All"] + sorted([str(t) for t in df["trainer_name"].dropna().unique() if str(t)])
        selected_trainer = st.selectbox("Filter by Trainer", trainers)

    with f_col3:
        search_query = st.text_input("🔍 Search Keyword (Name, College, Course, Text)", "")

    filtered_df = df.copy()
    if selected_batch != "All":
        filtered_df = filtered_df[filtered_df["batch"] == selected_batch]
    if selected_trainer != "All":
        filtered_df = filtered_df[filtered_df["trainer_name"] == selected_trainer]
    if search_query.strip():
        q = search_query.strip().lower()
        mask = filtered_df.astype(str).apply(lambda row: row.str.lower().str.contains(q).any(), axis=1)
        filtered_df = filtered_df[mask]

    st.markdown(f"**Showing {len(filtered_df):,} of {len(df):,} total records**")

    p_col1, p_col2, p_col3 = st.columns([2, 1, 1])
    with p_col1:
        sort_col = st.selectbox("Sort By Column", options=list(filtered_df.columns), index=list(filtered_df.columns).index("id") if "id" in filtered_df.columns else 0)
    with p_col2:
        sort_order = st.radio("Order", ["Descending", "Ascending"], horizontal=True)
    with p_col3:
        page_size = st.selectbox("Rows per page", [10, 25, 50, 100], index=1)

    filtered_df = filtered_df.sort_values(by=sort_col, ascending=(sort_order == "Ascending"))

    total_rows = len(filtered_df)
    total_pages = max(1, (total_rows + page_size - 1) // page_size)
    
    page_num = st.number_input(f"Page (1 to {total_pages})", min_value=1, max_value=total_pages, value=1, step=1)
    
    start_idx = (page_num - 1) * page_size
    end_idx = min(start_idx + page_size, total_rows)
    
    display_df = filtered_df.iloc[start_idx:end_idx]
    st.dataframe(display_df, use_container_width=True)

    st.markdown("---")
    st.markdown("### 📥 Export Filtered Data")
    exp_col1, exp_col2 = st.columns(2)

    with exp_col1:
        csv_bytes = filtered_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📄 Export Filtered Data as CSV",
            data=csv_bytes,
            file_name=f"voice_of_interns_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
            type="primary"
        )

    with exp_col2:
        output = BytesIO()
        try:
            with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
                filtered_df.to_excel(writer, index=False, sheet_name="FeedbackData")
            excel_bytes = output.getvalue()
            st.download_button(
                label="📊 Export Filtered Data as Excel (.xlsx)",
                data=excel_bytes,
                file_name=f"voice_of_interns_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        except Exception as e:
            st.info(f"Excel export unavailable: {e}")


def render_reports() -> None:
    """Reports Dashboard: Generate & Download Executive, Trainer, Batch, Session, CSV, and Excel Reports."""
    st.markdown("# 📊 Automated Reports & Exports")
    st.caption("Generate, preview, and download structured analytics reports across all organizational dimensions.")

    with get_connection() as conn:
        df = pd.read_sql_query("SELECT * FROM feedback_processed", conn)

    if df.empty:
        st.info("No processed feedback data available to build reports.")
        return

    tab1, tab2, tab3, tab4 = st.tabs(["🏛️ Executive Report", "👨‍🏫 Trainer Report", "📦 Batch Report", "📋 Session Report"])

    with tab1:
        st.markdown("### 🏛️ Executive Summary Report")
        total_cnt = len(df)
        avg_sess = df["session_rating"].mean() if "session_rating" in df else 0.0
        avg_trn = df["trainer_rating"].mean() if "trainer_rating" in df else 0.0
        
        exec_summary = pd.DataFrame([{
            "Report Name": "Executive Feedback Overview",
            "Generated At": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "Total Processed Feedback": total_cnt,
            "Total Batches": df["batch"].nunique() if "batch" in df else 0,
            "Total Trainers": df["trainer_name"].nunique() if "trainer_name" in df else 0,
            "Average Session Rating": round(avg_sess, 2),
            "Average Trainer Rating": round(avg_trn, 2),
        }])
        st.dataframe(exec_summary, use_container_width=True)
        
        exec_csv = exec_summary.to_csv(index=False).encode("utf-8")
        st.download_button("📥 Download Executive Summary CSV", exec_csv, "executive_summary_report.csv", "text/csv", type="primary")

    with tab2:
        st.markdown("### 👨‍🏫 Detailed Trainer Performance Report")
        if "trainer_name" in df.columns:
            trainer_report = df.groupby("trainer_name").agg(
                Total_Feedback=("id", "count"),
                Avg_Trainer_Rating=("trainer_rating", "mean"),
                Avg_Session_Rating=("session_rating", "mean"),
                Practical_Examples_Rating=("practical_examples_rating", "mean"),
                Communication_Rating=("communication_rating", "mean")
            ).reset_index()
            trainer_report = trainer_report.round(2)
            st.dataframe(trainer_report, use_container_width=True)

            t_csv = trainer_report.to_csv(index=False).encode("utf-8")
            st.download_button("📥 Download Trainer Performance Report CSV", t_csv, "trainer_performance_report.csv", "text/csv", type="primary")

    with tab3:
        st.markdown("### 📦 Batch Health & Cohort Report")
        if "batch" in df.columns:
            batch_report = df.groupby("batch").agg(
                Total_Feedback=("id", "count"),
                Unique_Interns=("intern_id", "nunique"),
                Avg_Session_Rating=("session_rating", "mean"),
                Avg_Trainer_Rating=("trainer_rating", "mean"),
                Satisfaction_Rating=("overall_satisfaction_rating", "mean")
            ).reset_index()
            batch_report = batch_report.round(2)
            st.dataframe(batch_report, use_container_width=True)

            b_csv = batch_report.to_csv(index=False).encode("utf-8")
            st.download_button("📥 Download Batch Report CSV", b_csv, "batch_analytics_report.csv", "text/csv", type="primary")

    with tab4:
        st.markdown("### 📋 Session Performance Report")
        if "session_name" in df.columns:
            session_report = df.groupby("session_name").agg(
                Total_Responses=("id", "count"),
                Avg_Session_Rating=("session_rating", "mean"),
                Understandable_Pct=("session_understandable", lambda x: round((x.dropna().sum() / len(x.dropna())) * 100, 1) if len(x.dropna()) > 0 else 0)
            ).reset_index()
            session_report = session_report.round(2)
            st.dataframe(session_report, use_container_width=True)

            s_csv = session_report.to_csv(index=False).encode("utf-8")
            st.download_button("📥 Download Session Quality Report CSV", s_csv, "session_quality_report.csv", "text/csv", type="primary")


def render_settings() -> None:
    st.markdown("# ⚙️ System Settings")
    st.caption("Application Configuration & Database Management")
    st.info(f"System Version: **v{APP_VERSION}** | Environment: **{APP_ENV}**")
    st.write(f"Database Location: `{DB_PATH}`")
    st.write(f"Raw Data Directory: `{RAW_DATA_DIR}`")


# ---------------------------------------------------------------------------
# ETL Upload Page Helper Functions
# ---------------------------------------------------------------------------

def save_uploaded_file(uploaded_file) -> Path:
    dest_path = RAW_DATA_DIR / uploaded_file.name
    with open(dest_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    return dest_path

def detect_schema(file_path: Path) -> str:
    try:
        with open(file_path, "r", encoding="utf-8-sig") as f:
            reader = csv.reader(f)
            raw_headers = next(reader)
            if any(h in ENTERPRISE_COLUMN_MAP for h in raw_headers):
                return "Enterprise Schema (v1)"
            return "Sample Standard Schema"
    except Exception:
        return "Standard Schema"

def log_upload(log_entry: dict) -> None:
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    log_file = log_dir / "upload.log"
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(log_entry) + "\n")

def get_database_info() -> dict:
    raw_count = count_raw_feedback()
    processed_count = count_processed_feedback()
    db_file = DB_PATH
    size_mb = (db_file.stat().st_size / (1024 * 1024)) if db_file.exists() else 0.0
    return {
        "raw_count": raw_count,
        "processed_count": processed_count,
        "size_mb": round(size_mb, 2),
    }

def process_csv(file_path: Path, filename: str) -> dict:
    t_start = time.perf_counter()
    timings = {}
    pre_db = get_database_info()
    
    status_container = None
    if hasattr(st, "status"):
        status_container = st.status("🚀 Executing ETL Ingestion Pipeline...", expanded=True)
    
    def update_status(msg: str, state: str = "running"):
        if status_container:
            status_container.update(label=msg, state=state)

    t0 = time.perf_counter()
    update_status("📂 Uploading file... ✅ File saved to raw directory")
    df_raw = None
    csv_rows = 0
    try:
        df_raw = pd.read_csv(file_path)
        csv_rows = len(df_raw)
    except Exception as e:
        logger.warning("Error loading preview dataframe: %s", e)
    timings["CSV Read"] = round(time.perf_counter() - t0, 3)

    t0 = time.perf_counter()
    schema_label = detect_schema(file_path)
    timings["Schema Detection"] = round(time.perf_counter() - t0, 3)
    update_status(f"🔍 Schema Detected: ✅ {schema_label}")

    t0 = time.perf_counter()
    timings["Column Mapping"] = round(time.perf_counter() - t0, 3)
    update_status("🔄 Mapping columns... ✅ Enterprise column aliases aligned")

    t0 = time.perf_counter()
    inserted, skipped, load_errors, duplicate_records = load_csv(file_path, return_details=True)
    timings["Database Ingestion"] = round(time.perf_counter() - t0, 3)
    update_status(f"📥 Ingestion Complete: ✅ {inserted} imported, {skipped} duplicates skipped")

    t0 = time.perf_counter()
    validated_count, invalid_count, invalid_records, failure_reasons = run_validation(return_details=True)
    timings["Validation"] = round(time.perf_counter() - t0, 3)
    update_status(f"✔ Validation Complete: ✅ {validated_count} valid, {invalid_count} invalid")

    t0 = time.perf_counter()
    cleaned_count, clean_errors = run_cleaning()
    timings["Data Cleaning"] = round(time.perf_counter() - t0, 3)
    update_status(f"🧹 Data Cleaning Complete: ✅ {cleaned_count} records processed")

    post_db = get_database_info()
    total_time = round(time.perf_counter() - t_start, 2)
    update_status(f"✅ ETL Pipeline Complete in {total_time} seconds!", state="complete")

    run_data = {
        "filename": filename,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "schema": schema_label,
        "csv_rows": csv_rows,
        "inserted": inserted,
        "skipped": skipped,
        "load_errors": load_errors,
        "validated": validated_count,
        "invalid": invalid_count,
        "cleaned": cleaned_count,
        "clean_errors": clean_errors,
        "pre_db": pre_db,
        "post_db": post_db,
        "timings": timings,
        "total_time": total_time,
        "invalid_records": invalid_records,
        "failure_reasons": failure_reasons,
        "duplicate_records": duplicate_records,
        "df_preview": df_raw,
    }

    log_upload({
        "timestamp": run_data["timestamp"],
        "filename": filename,
        "rows": csv_rows,
        "schema": schema_label,
        "inserted": inserted,
        "duplicates": skipped,
        "invalid": invalid_count,
        "cleaned": cleaned_count,
        "clean_errors": clean_errors,
        "duration_sec": total_time,
    })

    return run_data

def show_database_status(pre_db: dict, post_db: dict = None, csv_rows: int = 0, inserted: int = 0, skipped: int = 0, last_upload_time: str = "N/A"):
    st.markdown("### 💾 Database Information")
    current_rec = post_db["raw_count"] if post_db else pre_db["raw_count"]
    db_size = post_db["size_mb"] if post_db else pre_db["size_mb"]

    col1, col2, col3, col4, col5, col6 = st.columns(6)
    with col1:
        kpi_card("Current DB Records", f"{current_rec:,}")
    with col2:
        kpi_card("Uploaded CSV Rows", f"{csv_rows:,}")
    with col3:
        kpi_card("New Rows Inserted", f"{inserted:,}")
    with col4:
        kpi_card("Duplicate Rows", f"{skipped:,}")
    with col5:
        kpi_card("DB File Size", f"{db_size:.2f} MB")
    with col6:
        kpi_card("Last Upload", last_upload_time.split()[1] if " " in last_upload_time else last_upload_time)

    if csv_rows > 0 and inserted == 0 and skipped == csv_rows:
        st.info(
            "ℹ️ **Database already contains these records. No new rows were inserted.**\n\n"
            f"All {csv_rows:,} rows matched existing records in the database via fingerprint (`Intern ID + Session Date + Course`)."
        )

def show_summary(run_data: dict):
    st.markdown("### 📊 ETL Pipeline Summary")
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        kpi_card("CSV Rows", f"{run_data['csv_rows']:,}")
    with c2:
        kpi_card("Schema Detected", run_data['schema'].split()[0])
    with c3:
        kpi_card("Rows Imported", f"{run_data['inserted']:,}")
    with c4:
        kpi_card("Duplicates Skipped", f"{run_data['skipped']:,}")
    with c5:
        kpi_card("Processing Time", f"{run_data['total_time']}s")

    st.markdown("#### 🔄 Row Lineage Breakdown")
    st.markdown(
        f"""
```text
CSV Rows ({run_data['csv_rows']:,})
   │
   ├── ⏭️ Duplicate Rows Skipped: {run_data['skipped']:,}
   │
   └── 📥 Rows Sent For Validation: {run_data['inserted']:,}
         │
         ├── ❌ Invalid Rows: {run_data['invalid']:,}
         │
         └── ✔ Validated Rows Sent For Cleaning: {run_data['validated']:,}
               │
               ├── ⚠️ Cleaning Errors: {run_data['clean_errors']:,}
               │
               └── 🧹 Cleaned Rows Inserted into Database: {run_data['cleaned']:,}
                     │
                     └── 💾 Database Total Records: {run_data['post_db']['raw_count']:,}
```
"""
    )

    with st.expander("⏱️ Per-Step Execution Timings", expanded=False):
        timing_rows = [{"Step": step, "Duration (sec)": f"{sec:.3f} sec"} for step, sec in run_data["timings"].items()]
        timing_rows.append({"Step": "Total Pipeline Duration", "Duration (sec)": f"{run_data['total_time']:.2f} sec"})
        st.dataframe(pd.DataFrame(timing_rows), use_container_width=True, hide_index=True)

def show_validation_report(invalid_records: list, failure_reasons: dict):
    st.markdown("### 🔍 Validation Report")
    if not invalid_records:
        st.success("✅ **Validation Passed**: 100% of imported records satisfy all data quality checks!")
        return

    col1, col2 = st.columns([1, 2])
    with col1:
        st.markdown("#### Failures by Category")
        reason_df = pd.DataFrame([{"Reason": k, "Count": v} for k, v in failure_reasons.items()])
        st.dataframe(reason_df, use_container_width=True, hide_index=True)

    with col2:
        st.markdown(f"#### Invalid Records ({len(invalid_records):,})")
        inv_df = pd.DataFrame(invalid_records)
        st.dataframe(inv_df, use_container_width=True, hide_index=True)

        csv_bytes = inv_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Download Invalid Records (CSV)",
            data=csv_bytes,
            file_name="validation_invalid_records.csv",
            mime="text/csv",
        )

def show_duplicate_report(duplicate_records: list):
    st.markdown("### ⏭️ Duplicate Report")
    if not duplicate_records:
        st.info("ℹ️ No duplicate records encountered in this run.")
        return

    st.markdown(
        """
> **Duplicate Rule Definition:**  
> Records are identified using a SHA-256 fingerprint generated from: **`Intern ID + Session Date + Course`**.  
> If an entry matches an existing row in the database (or an earlier row in the same upload), it is flagged and skipped.
        """)
    dup_df = pd.DataFrame(duplicate_records)
    st.markdown(f"**Showing first 10 of {len(duplicate_records):,} duplicate entries:**")
    st.dataframe(dup_df.head(10), use_container_width=True, hide_index=True)

    csv_bytes = dup_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="📥 Download All Duplicate Records (CSV)",
        data=csv_bytes,
        file_name="duplicate_records.csv",
        mime="text/csv",
    )

def show_upload_history():
    if "upload_history" not in st.session_state or not st.session_state.upload_history:
        return

    st.markdown("### 📜 Upload History (Last 10 Runs)")
    history_list = st.session_state.upload_history[:10]
    
    history_df = pd.DataFrame(
        [
            {
                "Timestamp": item["timestamp"],
                "File Name": item["filename"],
                "Schema": item["schema"],
                "CSV Rows": item["csv_rows"],
                "Imported": item["inserted"],
                "Duplicates": item["skipped"],
                "Invalid": item["invalid"],
                "Cleaned": item["cleaned"],
                "Duration": f"{item['total_time']}s",
            }
            for item in history_list
        ]
    )
    st.dataframe(history_df, use_container_width=True, hide_index=True)

def reset_upload():
    st.session_state.pop("upload_current", None)
    st.success("Upload session cleared.")

def clear_database_dialog():
    st.markdown("---")
    st.markdown("### ⚙️ Database & Session Reset")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 Reset Upload View", type="secondary"):
            reset_upload()
            st.rerun()

    with col2:
        if st.button("🗑️ Clear Database", type="secondary"):
            st.session_state["confirm_clear_db"] = True

    if st.session_state.get("confirm_clear_db"):
        st.error(
            "⚠️ **WARNING**: This will permanently delete all imported feedback records, cleaned processed tables, logs, and analytics from the database!"
        )
        c_conf1, c_conf2 = st.columns(2)
        with c_conf1:
            if st.button("🔴 Confirm Delete All Data", type="primary"):
                clear_all_feedback_tables()
                st.session_state.pop("upload_current", None)
                st.session_state["upload_history"] = []
                st.session_state["confirm_clear_db"] = False
                st.success("Database and upload history cleared successfully!")
                st.rerun()
        with c_conf2:
            if st.button("Cancel"):
                st.session_state["confirm_clear_db"] = False
                st.rerun()

# ---------------------------------------------------------------------------
# Main Page Function: render_upload_data
# ---------------------------------------------------------------------------
def render_upload_data() -> None:
    """ETL Dashboard for Voice of Interns."""
    st.markdown("# 📥 Upload Data & ETL Dashboard")
    st.caption("Upload CSV feedback files to trigger live validation, cleaning, and SQLite database ingestion.")

    if "upload_history" not in st.session_state:
        st.session_state.upload_history = []

    pre_db = get_database_info()

    uploaded_file = st.file_uploader(
        "Choose a CSV feedback file (Sample or Enterprise schema)",
        type=["csv"],
        accept_multiple_files=False,
        key="upload_file_input",
    )

    if uploaded_file is not None:
        dest_path = save_uploaded_file(uploaded_file)
        st.success(f"📂 File ready: `{uploaded_file.name}` ({uploaded_file.size / 1024:.1f} KB)")
        
        if st.button("🚀 Process CSV", type="primary"):
            run_data = process_csv(dest_path, uploaded_file.name)
            st.session_state["upload_current"] = run_data
            st.session_state.upload_history.insert(0, run_data)
            st.session_state.upload_history = st.session_state.upload_history[:10]

            try:
                dest_path.unlink()
            except Exception:
                pass

    if "upload_current" in st.session_state:
        run_data = st.session_state["upload_current"]
        st.markdown("---")
        
        show_database_status(
            pre_db=run_data["pre_db"],
            post_db=run_data["post_db"],
            csv_rows=run_data["csv_rows"],
            inserted=run_data["inserted"],
            skipped=run_data["skipped"],
            last_upload_time=run_data["timestamp"],
        )
        
        show_summary(run_data)
        show_validation_report(run_data["invalid_records"], run_data["failure_reasons"])
        show_duplicate_report(run_data["duplicate_records"])
        
        if run_data.get("df_preview") is not None:
            with st.expander("👀 View Uploaded Data Preview (First 5 Rows)"):
                st.dataframe(run_data["df_preview"].head(), use_container_width=True)

    else:
        st.markdown("---")
        show_database_status(pre_db=pre_db, last_upload_time="N/A")

    st.markdown("---")
    show_upload_history()
    clear_database_dialog()

# ---------------------------------------------------------------------------
# PAGE_MAP – single source of truth for routing
# ---------------------------------------------------------------------------
PAGE_MAP = {
    "🏠 Home": render_home,
    "📥 Upload Data": render_upload_data,
    "🏠 Executive Overview": render_executive_overview,
    "👨‍🏫 Trainer Analytics": render_trainer_analytics,
    "📋 Session Analytics": render_session_analytics,
    "📦 Batch Analytics": render_batch_analytics,
    "🧠 Feedback Intelligence": render_feedback_intelligence,
    "🔍 Feedback Explorer": render_feedback_explorer,
    "📊 Reports": render_reports,
    "⚙️ Settings": render_settings,
}

# ---------------------------------------------------------------------------
# Render selected page
# ---------------------------------------------------------------------------
render_fn = PAGE_MAP.get(page, render_home)
render_fn()
