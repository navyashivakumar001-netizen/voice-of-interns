"""
Home page — Welcome landing page for Voice of Interns™.
"""

import streamlit as st
from database.db import get_connection


def render_home() -> None:
    """Render the Home landing page with a quick status summary."""
    st.markdown("# 🏠 Welcome to Voice of Interns™")
    st.markdown(
        "Your enterprise training-feedback and learning-analytics platform. "
        "Use the sidebar to navigate between pages."
    )

    st.markdown("---")

    # Quick status: show record counts from the database
    conn = get_connection()
    try:
        cur = conn.cursor()

        # Count cleaned feedback records
        try:
            cur.execute("SELECT COUNT(*) FROM cleaned_feedback")
            total_feedback = cur.fetchone()[0]
        except Exception:
            total_feedback = 0

        # Count sentiment records
        try:
            cur.execute("SELECT COUNT(*) FROM sentiment_results")
            total_sentiments = cur.fetchone()[0]
        except Exception:
            total_sentiments = 0

        # Count complaint records
        try:
            cur.execute("SELECT COUNT(*) FROM complaints")
            total_complaints = cur.fetchone()[0]
        except Exception:
            total_complaints = 0

    finally:
        conn.close()

    if total_feedback == 0:
        st.info("No data available. Please upload a CSV file.")
        return

    st.markdown("### 📈 Quick Status")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Feedback Records", total_feedback)
    with col2:
        st.metric("Sentiments Analyzed", total_sentiments)
    with col3:
        st.metric("Complaints Detected", total_complaints)
