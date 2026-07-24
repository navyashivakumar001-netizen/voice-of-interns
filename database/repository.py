"""
Voice of Interns™ — Database Repository
Handles all CRUD operations for the SQLite database.
"""
import sqlite3
import logging
from typing import Dict, List, Any, Optional
from pathlib import Path
from contextlib import contextmanager
from datetime import datetime

from database.db import get_connection

logger = logging.getLogger("voi.repository")

class DuplicateFeedbackError(Exception):
    """Raised when attempting to insert a feedback_id that already exists."""
    pass

@contextmanager
def get_db_cursor(db_path: Optional[Path] = None, commit: bool = False):
    """Context manager for obtaining a database cursor and handling transactions."""
    conn = get_connection(db_path)
    try:
        yield conn.cursor()
        if commit:
            conn.commit()
    except sqlite3.IntegrityError as e:
        conn.rollback()
        # Propagate integrity errors for specific handling
        raise
    except Exception as e:
        conn.rollback()
        logger.error(f"Database error in transaction: {e}")
        raise
    finally:
        conn.close()

# ── RAW FEEDBACK ─────────────────────────────────────────────────────────────

def feedback_exists(feedback_id: str, db_path: Optional[Path] = None) -> bool:
    with get_db_cursor(db_path) as cursor:
        cursor.execute("SELECT 1 FROM feedback_raw WHERE feedback_id = ?", (feedback_id,))
        return cursor.fetchone() is not None

def insert_raw_feedback(record: Dict[str, Any], db_path: Optional[Path] = None) -> int:
    if feedback_exists(record["feedback_id"], db_path):
        raise DuplicateFeedbackError(f"Feedback ID {record['feedback_id']} already exists.")
    
    # Ensure mandatory fields are present
    columns = list(record.keys())
    placeholders = ", ".join(["?"] * len(columns))
    sql = f"INSERT INTO feedback_raw ({', '.join(columns)}) VALUES ({placeholders})"
    
    with get_db_cursor(db_path, commit=True) as cursor:
        try:
            cursor.execute(sql, tuple(record[c] for c in columns))
            return cursor.lastrowid
        except sqlite3.IntegrityError as e:
            if "UNIQUE constraint failed: feedback_raw.feedback_id" in str(e):
                raise DuplicateFeedbackError(f"Feedback ID {record['feedback_id']} already exists.")
            raise

def get_raw_feedback_by_id(raw_id: int, db_path: Optional[Path] = None) -> Optional[sqlite3.Row]:
    with get_db_cursor(db_path) as cursor:
        cursor.execute("SELECT * FROM feedback_raw WHERE id = ?", (raw_id,))
        return cursor.fetchone()

def get_raw_feedback_by_feedback_id(feedback_id: str, db_path: Optional[Path] = None) -> Optional[sqlite3.Row]:
    with get_db_cursor(db_path) as cursor:
        cursor.execute("SELECT * FROM feedback_raw WHERE feedback_id = ?", (feedback_id,))
        return cursor.fetchone()

def get_pending_feedback(limit: Optional[int] = None, db_path: Optional[Path] = None) -> List[sqlite3.Row]:
    sql = "SELECT * FROM feedback_raw WHERE processing_status = 'pending' ORDER BY imported_at ASC"
    if limit is not None:
        sql += f" LIMIT {limit}"
    
    with get_db_cursor(db_path) as cursor:
        cursor.execute(sql)
        return cursor.fetchall()

def update_raw_processing_status(raw_id: int, status: str, validation_status: Optional[str] = None, db_path: Optional[Path] = None) -> None:
    now = datetime.utcnow().isoformat()
    if validation_status:
        sql = "UPDATE feedback_raw SET processing_status = ?, validation_status = ?, updated_at = ? WHERE id = ?"
        params = (status, validation_status, now, raw_id)
    else:
        sql = "UPDATE feedback_raw SET processing_status = ?, updated_at = ? WHERE id = ?"
        params = (status, now, raw_id)
        
    with get_db_cursor(db_path, commit=True) as cursor:
        cursor.execute(sql, params)

def count_raw_feedback(db_path: Optional[Path] = None) -> int:
    with get_db_cursor(db_path) as cursor:
        cursor.execute("SELECT COUNT(*) as count FROM feedback_raw")
        return cursor.fetchone()["count"]

# ── PROCESSED FEEDBACK ───────────────────────────────────────────────────────

def insert_processed_feedback(record: Dict[str, Any], db_path: Optional[Path] = None) -> int:
    columns = list(record.keys())
    placeholders = ", ".join(["?"] * len(columns))
    sql = f"INSERT INTO feedback_processed ({', '.join(columns)}) VALUES ({placeholders})"
    
    with get_db_cursor(db_path, commit=True) as cursor:
        cursor.execute(sql, tuple(record[c] for c in columns))
        return cursor.lastrowid

def get_processed_feedback_by_id(processed_id: int, db_path: Optional[Path] = None) -> Optional[sqlite3.Row]:
    with get_db_cursor(db_path) as cursor:
        cursor.execute("SELECT * FROM feedback_processed WHERE id = ?", (processed_id,))
        return cursor.fetchone()

def get_processed_feedback_by_feedback_id(feedback_id: str, db_path: Optional[Path] = None) -> Optional[sqlite3.Row]:
    with get_db_cursor(db_path) as cursor:
        cursor.execute("SELECT * FROM feedback_processed WHERE feedback_id = ?", (feedback_id,))
        return cursor.fetchone()

def count_processed_feedback(db_path: Optional[Path] = None) -> int:
    with get_db_cursor(db_path) as cursor:
        cursor.execute("SELECT COUNT(*) as count FROM feedback_processed")
        return cursor.fetchone()["count"]

# ── SENTIMENT ────────────────────────────────────────────────────────────────

def insert_sentiment_result(record: Dict[str, Any], db_path: Optional[Path] = None) -> int:
    columns = list(record.keys())
    placeholders = ", ".join(["?"] * len(columns))
    sql = f"INSERT INTO sentiment_results ({', '.join(columns)}) VALUES ({placeholders})"
    
    with get_db_cursor(db_path, commit=True) as cursor:
        cursor.execute(sql, tuple(record[c] for c in columns))
        return cursor.lastrowid

def get_sentiment_results_for_feedback(processed_feedback_id: int, db_path: Optional[Path] = None) -> List[sqlite3.Row]:
    with get_db_cursor(db_path) as cursor:
        cursor.execute("SELECT * FROM sentiment_results WHERE processed_feedback_id = ?", (processed_feedback_id,))
        return cursor.fetchall()

# ── COMPLAINTS ───────────────────────────────────────────────────────────────

def insert_complaint(record: Dict[str, Any], db_path: Optional[Path] = None) -> int:
    columns = list(record.keys())
    placeholders = ", ".join(["?"] * len(columns))
    sql = f"INSERT INTO complaints ({', '.join(columns)}) VALUES ({placeholders})"
    
    with get_db_cursor(db_path, commit=True) as cursor:
        # Ignore duplicate exactly matching complaint category on the same processed feedback
        try:
            cursor.execute(sql, tuple(record[c] for c in columns))
            return cursor.lastrowid
        except sqlite3.IntegrityError as e:
            if "UNIQUE constraint failed" in str(e):
                logger.warning(f"Duplicate complaint ignored: {record.get('complaint_category')} for processed_id {record.get('processed_feedback_id')}")
                return -1
            raise

def get_complaints_for_feedback(processed_feedback_id: int, db_path: Optional[Path] = None) -> List[sqlite3.Row]:
    with get_db_cursor(db_path) as cursor:
        cursor.execute("SELECT * FROM complaints WHERE processed_feedback_id = ?", (processed_feedback_id,))
        return cursor.fetchall()

# ── SUGGESTIONS ──────────────────────────────────────────────────────────────

def insert_suggestion(record: Dict[str, Any], db_path: Optional[Path] = None) -> int:
    columns = list(record.keys())
    placeholders = ", ".join(["?"] * len(columns))
    sql = f"INSERT INTO suggestions ({', '.join(columns)}) VALUES ({placeholders})"
    
    with get_db_cursor(db_path, commit=True) as cursor:
        try:
            cursor.execute(sql, tuple(record[c] for c in columns))
            return cursor.lastrowid
        except sqlite3.IntegrityError as e:
            if "UNIQUE constraint failed" in str(e):
                logger.warning(f"Duplicate suggestion ignored: {record.get('normalized_suggestion')} for processed_id {record.get('processed_feedback_id')}")
                return -1
            raise

def get_suggestions_for_feedback(processed_feedback_id: int, db_path: Optional[Path] = None) -> List[sqlite3.Row]:
    with get_db_cursor(db_path) as cursor:
        cursor.execute("SELECT * FROM suggestions WHERE processed_feedback_id = ?", (processed_feedback_id,))
        return cursor.fetchall()

# ── TOPICS ───────────────────────────────────────────────────────────────────

def insert_topic_request(record: Dict[str, Any], db_path: Optional[Path] = None) -> int:
    columns = list(record.keys())
    placeholders = ", ".join(["?"] * len(columns))
    sql = f"INSERT INTO topic_requests ({', '.join(columns)}) VALUES ({placeholders})"
    
    with get_db_cursor(db_path, commit=True) as cursor:
        try:
            cursor.execute(sql, tuple(record[c] for c in columns))
            return cursor.lastrowid
        except sqlite3.IntegrityError as e:
            if "UNIQUE constraint failed" in str(e):
                logger.warning(f"Duplicate topic ignored: {record.get('normalized_topic')} for processed_id {record.get('processed_feedback_id')}")
                return -1
            raise

def get_topics_for_feedback(processed_feedback_id: int, db_path: Optional[Path] = None) -> List[sqlite3.Row]:
    with get_db_cursor(db_path) as cursor:
        cursor.execute("SELECT * FROM topic_requests WHERE processed_feedback_id = ?", (processed_feedback_id,))
        return cursor.fetchall()

# ── PROCESSING LOG ───────────────────────────────────────────────────────────

def insert_processing_log(record: Dict[str, Any], db_path: Optional[Path] = None) -> int:
    columns = list(record.keys())
    placeholders = ", ".join(["?"] * len(columns))
    sql = f"INSERT INTO processing_log ({', '.join(columns)}) VALUES ({placeholders})"
    
    with get_db_cursor(db_path, commit=True) as cursor:
        cursor.execute(sql, tuple(record[c] for c in columns))
        return cursor.lastrowid

def get_processing_logs_for_feedback(feedback_id: str, db_path: Optional[Path] = None) -> List[sqlite3.Row]:
    with get_db_cursor(db_path) as cursor:
        cursor.execute("SELECT * FROM processing_log WHERE feedback_id = ? ORDER BY id ASC", (feedback_id,))
        return cursor.fetchall()

# ── UTILITY ──────────────────────────────────────────────────────────────────

def get_table_counts(db_path: Optional[Path] = None) -> Dict[str, int]:
    tables = [
        "feedback_raw", "feedback_processed", "sentiment_results", 
        "complaints", "suggestions", "topic_requests", "processing_log"
    ]
    counts = {}
    with get_db_cursor(db_path) as cursor:
        for t in tables:
            cursor.execute(f"SELECT COUNT(*) as count FROM {t}")
            counts[t] = cursor.fetchone()["count"]
    return counts

def clear_all_feedback_tables(db_path: Optional[Path] = None) -> None:
    """Clear all records from all feedback-related tables."""
    tables = [
        "sentiment_results", "complaints", "suggestions", "topic_requests",
        "feedback_processed", "feedback_raw", "processing_log"
    ]
    with get_db_cursor(db_path, commit=True) as cursor:
        # Disable foreign keys temporarily for truncation or delete in order
        cursor.execute("PRAGMA foreign_keys = OFF")
        for t in tables:
            cursor.execute(f"DELETE FROM {t}")
            # Reset autoincrement counters if sqlite_sequence exists
            cursor.execute(f"DELETE FROM sqlite_sequence WHERE name = '{t}'")
        cursor.execute("PRAGMA foreign_keys = ON")
    logger.info("Cleared all feedback-related database tables.")

