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

def get_raw_feedback_by_id(raw_id: int, db_path: Optional[Path] = None) -> Optional[Dict[str, Any]]:
    with get_db_cursor(db_path) as cursor:
        cursor.execute("SELECT * FROM feedback_raw WHERE id = ?", (raw_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

def get_raw_feedback_by_feedback_id(feedback_id: str, db_path: Optional[Path] = None) -> Optional[Dict[str, Any]]:
    with get_db_cursor(db_path) as cursor:
        cursor.execute("SELECT * FROM feedback_raw WHERE feedback_id = ?", (feedback_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

def get_pending_feedback(limit: Optional[int] = None, db_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    sql = "SELECT * FROM feedback_raw WHERE processing_status = 'pending' ORDER BY imported_at ASC"
    if limit is not None:
        sql += f" LIMIT {limit}"
    
    with get_db_cursor(db_path) as cursor:
        cursor.execute(sql)
        return [dict(r) for r in cursor.fetchall()]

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

def get_processed_feedback_by_id(processed_id: int, db_path: Optional[Path] = None) -> Optional[Dict[str, Any]]:
    with get_db_cursor(db_path) as cursor:
        cursor.execute("SELECT * FROM feedback_processed WHERE id = ?", (processed_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

def get_processed_feedback_by_feedback_id(feedback_id: str, db_path: Optional[Path] = None) -> Optional[Dict[str, Any]]:
    with get_db_cursor(db_path) as cursor:
        cursor.execute("SELECT * FROM feedback_processed WHERE feedback_id = ?", (feedback_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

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

def get_sentiment_results_for_feedback(processed_feedback_id: int, db_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    with get_db_cursor(db_path) as cursor:
        cursor.execute("SELECT * FROM sentiment_results WHERE processed_feedback_id = ?", (processed_feedback_id,))
        return [dict(r) for r in cursor.fetchall()]

# ── COMPLAINTS ───────────────────────────────────────────────────────────────

def insert_complaint(record: Dict[str, Any], db_path: Optional[Path] = None) -> int:
    columns = list(record.keys())
    placeholders = ", ".join(["?"] * len(columns))
    sql = f"INSERT INTO complaints ({', '.join(columns)}) VALUES ({placeholders})"
    
    with get_db_cursor(db_path, commit=True) as cursor:
        try:
            cursor.execute(sql, tuple(record[c] for c in columns))
            return cursor.lastrowid
        except sqlite3.IntegrityError as e:
            if "UNIQUE constraint failed" in str(e):
                logger.warning(f"Duplicate complaint ignored: {record.get('complaint_category')} for processed_id {record.get('processed_feedback_id')}")
                return -1
            raise

def get_complaints_for_feedback(processed_feedback_id: int, db_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    with get_db_cursor(db_path) as cursor:
        cursor.execute("SELECT * FROM complaints WHERE processed_feedback_id = ?", (processed_feedback_id,))
        return [dict(r) for r in cursor.fetchall()]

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

def get_suggestions_for_feedback(processed_feedback_id: int, db_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    with get_db_cursor(db_path) as cursor:
        cursor.execute("SELECT * FROM suggestions WHERE processed_feedback_id = ?", (processed_feedback_id,))
        return [dict(r) for r in cursor.fetchall()]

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

def get_topics_for_feedback(processed_feedback_id: int, db_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    with get_db_cursor(db_path) as cursor:
        cursor.execute("SELECT * FROM topic_requests WHERE processed_feedback_id = ?", (processed_feedback_id,))
        return [dict(r) for r in cursor.fetchall()]

# ── PROCESSING LOG ───────────────────────────────────────────────────────────

def insert_processing_log(record: Dict[str, Any], db_path: Optional[Path] = None) -> int:
    columns = list(record.keys())
    placeholders = ", ".join(["?"] * len(columns))
    sql = f"INSERT INTO processing_log ({', '.join(columns)}) VALUES ({placeholders})"
    
    with get_db_cursor(db_path, commit=True) as cursor:
        cursor.execute(sql, tuple(record[c] for c in columns))
        return cursor.lastrowid

def get_processing_logs_for_feedback(feedback_id: str, db_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    with get_db_cursor(db_path) as cursor:
        cursor.execute("SELECT * FROM processing_log WHERE feedback_id = ? ORDER BY id ASC", (feedback_id,))
        return [dict(r) for r in cursor.fetchall()]

# ── DATASETS (V2) ─────────────────────────────────────────────────────────────

def create_dataset(record: Dict[str, Any], db_path: Optional[Path] = None) -> str:
    """Insert a new dataset record."""
    columns = list(record.keys())
    placeholders = ", ".join(["?"] * len(columns))
    sql = f"INSERT INTO datasets ({', '.join(columns)}) VALUES ({placeholders})"
    with get_db_cursor(db_path, commit=True) as cursor:
        cursor.execute(sql, tuple(record[c] for c in columns))
    return record["dataset_id"]

def get_all_datasets(include_archived: bool = True, db_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    """Retrieve all datasets sorted by creation date."""
    sql = "SELECT * FROM datasets"
    if not include_archived:
        sql += " WHERE is_archived = 0"
    sql += " ORDER BY created_at DESC"
    with get_db_cursor(db_path) as cursor:
        cursor.execute(sql)
        return [dict(r) for r in cursor.fetchall()]

def get_dataset_by_id(dataset_id: str, db_path: Optional[Path] = None) -> Optional[Dict[str, Any]]:
    with get_db_cursor(db_path) as cursor:
        cursor.execute("SELECT * FROM datasets WHERE dataset_id = ?", (dataset_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

def get_active_dataset(db_path: Optional[Path] = None) -> Optional[Dict[str, Any]]:
    """Get the currently flagged active dataset (or the latest created dataset)."""
    with get_db_cursor(db_path) as cursor:
        cursor.execute("SELECT * FROM datasets WHERE is_active = 1 LIMIT 1")
        row = cursor.fetchone()
        if not row:
            cursor.execute("SELECT * FROM datasets ORDER BY created_at DESC LIMIT 1")
            row = cursor.fetchone()
        return dict(row) if row else None

def set_active_dataset(dataset_id: str, db_path: Optional[Path] = None) -> None:
    """Set specified dataset as active and reset all others to inactive."""
    with get_db_cursor(db_path, commit=True) as cursor:
        cursor.execute("UPDATE datasets SET is_active = 0")
        cursor.execute("UPDATE datasets SET is_active = 1 WHERE dataset_id = ?", (dataset_id,))

def update_dataset(dataset_id: str, updates: Dict[str, Any], db_path: Optional[Path] = None) -> None:
    set_clause = ", ".join([f"{k} = ?" for k in updates.keys()])
    sql = f"UPDATE datasets SET {set_clause} WHERE dataset_id = ?"
    params = tuple(updates.values()) + (dataset_id,)
    with get_db_cursor(db_path, commit=True) as cursor:
        cursor.execute(sql, params)

def archive_dataset(dataset_id: str, archive: bool = True, db_path: Optional[Path] = None) -> None:
    val = 1 if archive else 0
    with get_db_cursor(db_path, commit=True) as cursor:
        cursor.execute("UPDATE datasets SET is_archived = ? WHERE dataset_id = ?", (val, dataset_id))

def delete_dataset(dataset_id: str, db_path: Optional[Path] = None) -> None:
    """Cascade delete dataset and all associated feedback & metadata records."""
    with get_db_cursor(db_path, commit=True) as cursor:
        cursor.execute("PRAGMA foreign_keys = OFF;")
        cursor.execute("DELETE FROM sentiment_results WHERE processed_feedback_id IN (SELECT id FROM feedback_processed WHERE dataset_id = ?);", (dataset_id,))
        cursor.execute("DELETE FROM complaints WHERE processed_feedback_id IN (SELECT id FROM feedback_processed WHERE dataset_id = ?);", (dataset_id,))
        cursor.execute("DELETE FROM suggestions WHERE processed_feedback_id IN (SELECT id FROM feedback_processed WHERE dataset_id = ?);", (dataset_id,))
        cursor.execute("DELETE FROM topic_requests WHERE processed_feedback_id IN (SELECT id FROM feedback_processed WHERE dataset_id = ?);", (dataset_id,))
        cursor.execute("DELETE FROM column_metadata WHERE dataset_id = ?;", (dataset_id,))
        cursor.execute("DELETE FROM dataset_capabilities WHERE dataset_id = ?;", (dataset_id,))
        cursor.execute("DELETE FROM dynamic_metrics WHERE dataset_id = ?;", (dataset_id,))
        cursor.execute("DELETE FROM questionnaire_versions WHERE dataset_id = ?;", (dataset_id,))
        cursor.execute("DELETE FROM dataset_history WHERE dataset_id = ?;", (dataset_id,))
        cursor.execute("DELETE FROM feedback_processed WHERE dataset_id = ?;", (dataset_id,))
        cursor.execute("DELETE FROM feedback_raw WHERE dataset_id = ?;", (dataset_id,))
        cursor.execute("DELETE FROM datasets WHERE dataset_id = ?;", (dataset_id,))
        cursor.execute("PRAGMA foreign_keys = ON;")
    logger.info("Deleted dataset %s and associated feedback & metadata rows.", dataset_id)

def count_raw_feedback(dataset_id: Optional[str] = None, db_path: Optional[Path] = None) -> int:
    with get_db_cursor(db_path) as cursor:
        if dataset_id and dataset_id != "ALL":
            cursor.execute("SELECT COUNT(*) as count FROM feedback_raw WHERE dataset_id = ?", (dataset_id,))
        else:
            cursor.execute("SELECT COUNT(*) as count FROM feedback_raw")
        return cursor.fetchone()["count"]

def count_processed_feedback(dataset_id: Optional[str] = None, db_path: Optional[Path] = None) -> int:
    with get_db_cursor(db_path) as cursor:
        if dataset_id and dataset_id != "ALL":
            cursor.execute("SELECT COUNT(*) as count FROM feedback_processed WHERE dataset_id = ?", (dataset_id,))
        else:
            cursor.execute("SELECT COUNT(*) as count FROM feedback_processed")
        return cursor.fetchone()["count"]

# ── UTILITY ──────────────────────────────────────────────────────────────────

def get_table_counts(db_path: Optional[Path] = None) -> Dict[str, int]:
    tables = [
        "datasets", "feedback_raw", "feedback_processed", "sentiment_results", 
        "complaints", "suggestions", "topic_requests", "processing_log"
    ]
    counts = {}
    with get_db_cursor(db_path) as cursor:
        for t in tables:
            cursor.execute(f"SELECT COUNT(*) as count FROM {t}")
            counts[t] = cursor.fetchone()["count"]
    return counts

def clear_all_feedback_tables(db_path: Optional[Path] = None) -> Dict[str, int]:
    """Clear all records from all 13 database tables and reset autoincrement sequence numbers."""
    tables = [
        "sentiment_results", "complaints", "suggestions", "topic_requests",
        "feedback_processed", "feedback_raw", "processing_log", "dataset_history",
        "dynamic_metrics", "column_metadata", "dataset_capabilities",
        "questionnaire_versions", "datasets"
    ]
    counts = {}
    with get_db_cursor(db_path, commit=True) as cursor:
        cursor.execute("PRAGMA foreign_keys = OFF;")
        for t in tables:
            try:
                cursor.execute(f"DELETE FROM {t};")
                cursor.execute("DELETE FROM sqlite_sequence WHERE name = ?;", (t,))
            except sqlite3.OperationalError:
                pass
        cursor.execute("PRAGMA foreign_keys = ON;")
        
        for t in tables:
            try:
                cursor.execute(f"SELECT COUNT(*) FROM {t};")
                counts[t] = cursor.fetchone()[0]
            except sqlite3.OperationalError:
                counts[t] = 0
                
    logger.info("Database reset complete. All 13 table rows cleared.")
    return counts

def reset_database(db_path: Optional[Path] = None) -> Dict[str, int]:
    """Alias for clear_all_feedback_tables performing a complete database reset."""
    return clear_all_feedback_tables(db_path)

