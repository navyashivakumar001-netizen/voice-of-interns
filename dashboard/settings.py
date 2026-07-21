"""
Settings page — Application configuration and database management.
"""

import streamlit as st
from config.settings import APP_NAME, APP_VERSION, APP_ENV, DB_PATH
from database.db import get_connection


def render_settings() -> None:
    """Render the Settings page with app info and database management."""
    st.markdown("# ⚙️ Settings")

    # ── Application Info ─────────────────────────────────────
    st.markdown("### 📋 Application Info")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Application", APP_NAME)
    with col2:
        st.metric("Version", APP_VERSION)
    with col3:
        st.metric("Environment", APP_ENV)

    st.markdown("---")

    # ── Database Info ────────────────────────────────────────
    st.markdown("### 🗄️ Database")
    st.markdown(f"**Path:** `{DB_PATH}`")

    conn = get_connection()
    try:
        cur = conn.cursor()

        # List all tables and their row counts
        cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
        tables = [row[0] for row in cur.fetchall()]

        if tables:
            table_info = []
            for table_name in tables:
                try:
                    cur.execute(f"SELECT COUNT(*) FROM [{table_name}]")
                    count = cur.fetchone()[0]
                except Exception:
                    count = "—"
                table_info.append({"Table": table_name, "Rows": count})

            st.dataframe(table_info, use_container_width=True)
        else:
            st.info("No tables found in the database.")
    finally:
        conn.close()

    st.markdown("---")

    # ── Danger Zone ──────────────────────────────────────────
    st.markdown("### ⚠️ Danger Zone")
    st.markdown("Clear all data from the database. This action cannot be undone.")

    if st.button("🗑️ Clear All Data", type="secondary"):
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cur.fetchall()]
            for table_name in tables:
                cur.execute(f"DELETE FROM [{table_name}]")
            conn.commit()
            st.success("✅ All data has been cleared.")
            st.rerun()
        except Exception as e:
            st.error(f"Error clearing data: {e}")
        finally:
            conn.close()
