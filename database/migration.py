"""
Voice of Interns™ — SQLite Database Migration Utility (V1 to V2 Enterprise)
Safe migration layer for multi-dataset intelligence platform support.
"""
import logging
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional

logger = logging.getLogger("voi.database.migration")

DEFAULT_DATASET_ID = "default_ds_v1"

def run_migrations(conn: sqlite3.Connection) -> None:
    """
    Execute V1 to V2 database migration idempotently.
    Adds `datasets`, `dataset_capabilities`, `column_metadata`, `questionnaire_versions`,
    `dynamic_metrics`, `dataset_history` tables, updates schema columns, and maps V1 data.
    """
    cursor = conn.cursor()

    # Helper function to check if column exists in table
    def column_exists(table: str, column: str) -> bool:
        cursor.execute(f"PRAGMA table_info({table})")
        return any(row[1] == column for row in cursor.fetchall())

    # 1. Create metadata tables if missing
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS datasets (
        dataset_id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        description TEXT,
        internship_cycle TEXT,
        reporting_period TEXT,
        questionnaire_version TEXT,
        upload_date TEXT NOT NULL,
        filename TEXT NOT NULL,
        total_records INTEGER DEFAULT 0,
        processing_status TEXT DEFAULT 'processed',
        is_active INTEGER DEFAULT 0,
        is_archived INTEGER DEFAULT 0,
        data_quality_score REAL DEFAULT 100.0,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # Add missing V2 columns to `datasets` if created by earlier V1 migration
    if not column_exists("datasets", "reporting_period"):
        cursor.execute("ALTER TABLE datasets ADD COLUMN reporting_period TEXT")
    if not column_exists("datasets", "questionnaire_version"):
        cursor.execute("ALTER TABLE datasets ADD COLUMN questionnaire_version TEXT")

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS dataset_capabilities (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        dataset_id TEXT NOT NULL,
        capability_key TEXT NOT NULL,
        is_available INTEGER DEFAULT 1,
        unlocked_by_columns TEXT,
        fallback_strategy TEXT,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(dataset_id) REFERENCES datasets(dataset_id) ON DELETE CASCADE
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS column_metadata (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        dataset_id TEXT NOT NULL,
        raw_header TEXT NOT NULL,
        canonical_name TEXT NOT NULL,
        data_type TEXT NOT NULL,
        category TEXT NOT NULL,
        is_mandatory INTEGER DEFAULT 0,
        is_dynamic INTEGER DEFAULT 0,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(dataset_id) REFERENCES datasets(dataset_id) ON DELETE CASCADE
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS questionnaire_versions (
        version_id TEXT PRIMARY KEY,
        version_name TEXT NOT NULL,
        dataset_id TEXT,
        total_questions INTEGER DEFAULT 0,
        mandatory_questions INTEGER DEFAULT 0,
        dynamic_questions INTEGER DEFAULT 0,
        header_fingerprint TEXT,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS dynamic_metrics (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        dataset_id TEXT NOT NULL,
        metric_key TEXT NOT NULL,
        display_name TEXT NOT NULL,
        metric_type TEXT NOT NULL,
        raw_column TEXT NOT NULL,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(dataset_id) REFERENCES datasets(dataset_id) ON DELETE CASCADE
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS dataset_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        dataset_id TEXT NOT NULL,
        action TEXT NOT NULL,
        details TEXT,
        performed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 2. Add V2 columns to `feedback_raw` if missing
    raw_v2_cols = [
        ("dataset_id", "TEXT DEFAULT 'default_ds_v1'"),
        ("department", "TEXT"),
        ("cgpa", "REAL"),
        ("internship_domain", "TEXT"),
        ("completion_status", "TEXT DEFAULT 'Completed'"),
        ("post_internship_requests", "TEXT"),
        ("ppo_interest", "INTEGER DEFAULT 0"),
        ("requested_skills", "TEXT"),
        ("attendance_status", "TEXT"),
        ("attendance_percentage", "REAL"),
        ("project_name", "TEXT"),
        ("mentor_name", "TEXT"),
        ("dynamic_attributes", "TEXT"),
    ]

    for col_name, col_type in raw_v2_cols:
        if not column_exists("feedback_raw", col_name):
            cursor.execute(f"ALTER TABLE feedback_raw ADD COLUMN {col_name} {col_type}")

    # 3. Add V2 columns to `feedback_processed` if missing
    proc_v2_cols = [
        ("dataset_id", "TEXT DEFAULT 'default_ds_v1'"),
        ("department", "TEXT"),
        ("cgpa", "REAL"),
        ("internship_domain", "TEXT"),
        ("completion_status", "TEXT DEFAULT 'Completed'"),
        ("post_internship_requests", "TEXT"),
        ("ppo_interest", "INTEGER DEFAULT 0"),
        ("requested_skills", "TEXT"),
        ("attendance_status", "TEXT"),
        ("attendance_percentage", "REAL"),
        ("project_name", "TEXT"),
        ("mentor_name", "TEXT"),
        ("dynamic_attributes", "TEXT"),
    ]

    for col_name, col_type in proc_v2_cols:
        if not column_exists("feedback_processed", col_name):
            cursor.execute(f"ALTER TABLE feedback_processed ADD COLUMN {col_name} {col_type}")

    # 4. Link any existing unassigned feedback rows to default_ds_v1 if present
    cursor.execute("UPDATE feedback_raw SET dataset_id = ? WHERE dataset_id IS NULL OR dataset_id = ''", (DEFAULT_DATASET_ID,))
    cursor.execute("UPDATE feedback_processed SET dataset_id = ? WHERE dataset_id IS NULL OR dataset_id = ''", (DEFAULT_DATASET_ID,))

    # 6. Ensure indices on dataset_id
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_raw_dataset_id ON feedback_raw(dataset_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_processed_dataset_id ON feedback_processed(dataset_id);")

    conn.commit()
    logger.info("V1 to V2 database migration completed successfully.")
