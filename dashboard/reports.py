"""
Reports page — Export and download analytics reports.
"""

import streamlit as st
import pandas as pd
from database.db import get_connection


def render_reports() -> None:
    """Render the Reports page with downloadable data exports."""
    st.markdown("# 📑 Reports")
    st.markdown("Download analytics data as CSV files.")

    conn = get_connection()
    try:
        cur = conn.cursor()

        # Check if there is any data
        try:
            cur.execute("SELECT COUNT(*) FROM cleaned_feedback")
            total = cur.fetchone()[0]
        except Exception:
            total = 0

        if total == 0:
            st.info("No data available. Please upload a CSV file.")
            return

        st.markdown("---")

        # ── Cleaned Feedback Export ──────────────────────────
        st.markdown("### 📂 Cleaned Feedback")
        try:
            df_feedback = pd.read_sql_query("SELECT * FROM cleaned_feedback", conn)
            st.dataframe(df_feedback.head(10), use_container_width=True)
            st.download_button(
                label="⬇️ Download Cleaned Feedback CSV",
                data=df_feedback.to_csv(index=False),
                file_name="cleaned_feedback.csv",
                mime="text/csv",
            )
        except Exception:
            st.caption("Cleaned feedback table not available.")

        st.markdown("---")

        # ── Sentiment Results Export ─────────────────────────
        st.markdown("### 🧠 Sentiment Results")
        try:
            df_sentiment = pd.read_sql_query("SELECT * FROM sentiment_results", conn)
            if not df_sentiment.empty:
                st.dataframe(df_sentiment.head(10), use_container_width=True)
                st.download_button(
                    label="⬇️ Download Sentiment Results CSV",
                    data=df_sentiment.to_csv(index=False),
                    file_name="sentiment_results.csv",
                    mime="text/csv",
                )
            else:
                st.caption("No sentiment data available yet.")
        except Exception:
            st.caption("Sentiment results table not available.")

        st.markdown("---")

        # ── Complaints Export ────────────────────────────────
        st.markdown("### 🚨 Complaints")
        try:
            df_complaints = pd.read_sql_query("SELECT * FROM complaints", conn)
            if not df_complaints.empty:
                st.dataframe(df_complaints.head(10), use_container_width=True)
                st.download_button(
                    label="⬇️ Download Complaints CSV",
                    data=df_complaints.to_csv(index=False),
                    file_name="complaints.csv",
                    mime="text/csv",
                )
            else:
                st.caption("No complaints detected yet.")
        except Exception:
            st.caption("Complaints table not available.")

    finally:
        conn.close()
