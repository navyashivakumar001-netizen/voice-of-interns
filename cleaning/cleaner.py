"""
Voice of Interns™ — Data Cleaning Engine
Transforms validated raw feedback into normalized processed feedback.
"""
import logging
import sqlite3
from typing import Dict, Any, Optional, Tuple
from pathlib import Path
from datetime import datetime

from database.db import get_connection
from database.repository import (
    get_pending_feedback,
    update_raw_processing_status,
    insert_processed_feedback,
    insert_processing_log
)

logger = logging.getLogger("voi.cleaning.cleaner")

def clean_whitespace(text: Any) -> str:
    """Trim spaces and normalize whitespace."""
    if not text:
        return ""
    # Replace multiple spaces with single space and trim
    return " ".join(str(text).split())

def clean_analytical_text(text: Any) -> str:
    """Trim spaces, normalize whitespace, and lowercase for text analysis."""
    if not text:
        return ""
    return " ".join(str(text).split()).lower()

def normalize_boolean(val: Any) -> Optional[int]:
    """Convert Yes/No/Maybe variants to 1/0 or return None if invalid."""
    if not val:
        return None
    s = str(val).strip().lower()
    if s in ["yes", "true", "1", "y", "1.0"]:
        return 1
    elif s in ["no", "false", "0", "n", "0.0"]:
        return 0
    elif s == "maybe":
        return 1
    try:
        num = float(s)
        if num >= 3.0:
            return 1
        elif num >= 1.0:
            return 0
    except (ValueError, TypeError):
        pass
    return None

def normalize_rating(val: Any) -> Optional[int]:
    """Convert rating to integer between 1 and 5, or return None if invalid."""
    if not val:
        return None
    s = str(val).strip()
    try:
        num = int(float(s))
        if 1 <= num <= 5:
            return num
    except (ValueError, TypeError):
        pass
    return None

def build_combined_text(record: Dict[str, str]) -> str:
    """Combine cleaned analytical text fields for unified sentiment analysis."""
    parts = []
    for field in ["liked_most_clean", "improvement_feedback_clean", "suggestions_text_clean", "topics_to_learn_clean"]:
        if record.get(field):
            parts.append(record[field])
    return " . ".join(parts)

def process_record(raw_row: sqlite3.Row) -> Dict[str, Any]:
    """Transform a raw sqlite3.Row into a processed dictionary."""
    processed = {
        "feedback_id": raw_row["feedback_id"],
        "raw_feedback_id": raw_row["id"],
        "timestamp": clean_whitespace(raw_row["timestamp"]),
        "intern_name": clean_whitespace(raw_row["intern_name"]),
        "intern_id": clean_whitespace(raw_row["intern_id"]).upper(),
        "email": clean_whitespace(raw_row["email"]).lower(),
        "college": clean_whitespace(raw_row["college"]),
        "batch": clean_whitespace(raw_row["batch"]),
        "session_name": clean_whitespace(raw_row["session_name"]),
        "trainer_name": clean_whitespace(raw_row["trainer_name"]),
        "session_date": clean_whitespace(raw_row["session_date"]),
        
        "trainer_rating": normalize_rating(raw_row["trainer_rating"]),
        "session_rating": normalize_rating(raw_row["session_rating"]),
        "practical_examples_rating": normalize_rating(raw_row["practical_examples_rating"]),
        "communication_rating": normalize_rating(raw_row["communication_rating"]),
        "doubt_clarification_rating": normalize_rating(raw_row["doubt_clarification_rating"]),
        "overall_satisfaction_rating": normalize_rating(raw_row["overall_satisfaction_rating"]),
        
        "session_understandable": normalize_boolean(raw_row["session_understandable"]),
        "attend_same_trainer_again": normalize_boolean(raw_row["attend_same_trainer_again"]),
        
        "liked_most_clean": clean_analytical_text(raw_row["liked_most"]),
        "improvement_feedback_clean": clean_analytical_text(raw_row["improvement_feedback"]),
        "suggestions_text_clean": clean_analytical_text(raw_row["suggestions_text"]),
        "topics_to_learn_clean": clean_analytical_text(raw_row["topics_to_learn"]),
        
        "dataset_id": raw_row["dataset_id"] if "dataset_id" in raw_row.keys() and raw_row["dataset_id"] else "default_ds_v1",
        "department": raw_row["department"] if "department" in raw_row.keys() else None,
        "cgpa": raw_row["cgpa"] if "cgpa" in raw_row.keys() else None,
        "internship_domain": raw_row["internship_domain"] if "internship_domain" in raw_row.keys() else None,
        "completion_status": raw_row["completion_status"] if "completion_status" in raw_row.keys() and raw_row["completion_status"] else "Completed",
        "post_internship_requests": raw_row["post_internship_requests"] if "post_internship_requests" in raw_row.keys() else None,
        "ppo_interest": raw_row["ppo_interest"] if "ppo_interest" in raw_row.keys() else 0,
        "requested_skills": raw_row["requested_skills"] if "requested_skills" in raw_row.keys() else None,
        "attendance_status": raw_row["attendance_status"] if "attendance_status" in raw_row.keys() else None,
        "attendance_percentage": raw_row["attendance_percentage"] if "attendance_percentage" in raw_row.keys() else None,
        "project_name": raw_row["project_name"] if "project_name" in raw_row.keys() else None,
        "mentor_name": raw_row["mentor_name"] if "mentor_name" in raw_row.keys() else None,
        "dynamic_attributes": raw_row["dynamic_attributes"] if "dynamic_attributes" in raw_row.keys() else None,

        "processed_at": datetime.utcnow().isoformat(),
        "processing_version": "2.0",
        "processing_status": "completed"
    }
    
    processed["combined_feedback_clean"] = build_combined_text(processed)
    return processed

def run_cleaning(db_path: Path = None) -> Tuple[int, int]:
    """
    Reads records that have been validated and transforms them.
    (We assume 'validated' status means it's ready for cleaning)
    Returns (cleaned_count, error_count).
    """
    with get_connection(db_path) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM feedback_raw WHERE processing_status = 'validated' AND validation_status = 'valid' AND is_duplicate = 0")
        records = cursor.fetchall()

    if not records:
        logger.info("No validated records ready for cleaning.")
        return 0, 0
        
    cleaned_count = 0
    error_count = 0
    
    logger.info(f"Cleaning {len(records)} validated records.")
    
    with get_connection(db_path) as conn:
        cursor = conn.cursor()
        now = datetime.utcnow().isoformat()
        for row in records:
            raw_id = row["id"]
            feedback_id = row["feedback_id"]
            
            try:
                processed_data = process_record(row)
                
                # Insert into feedback_processed
                cols = list(processed_data.keys())
                placeholders = ", ".join(["?"] * len(cols))
                sql_ins = f"INSERT INTO feedback_processed ({', '.join(cols)}) VALUES ({placeholders})"
                cursor.execute(sql_ins, tuple(processed_data[c] for c in cols))
                
                # Update feedback_raw status
                cursor.execute("UPDATE feedback_raw SET processing_status = 'cleaned', updated_at = ? WHERE id = ?", (now, raw_id))
                
                # Processing log
                cursor.execute(
                    "INSERT INTO processing_log (feedback_id, raw_feedback_id, processing_stage, status, message) VALUES (?, ?, ?, ?, ?)",
                    (feedback_id, raw_id, "cleaning", "completed", "Data cleaned and normalized successfully.")
                )
                cleaned_count += 1
            except Exception as e:
                error_count += 1
                logger.error(f"Error cleaning record {feedback_id}: {e}")
                cursor.execute("UPDATE feedback_raw SET processing_status = 'cleaning_failed', updated_at = ? WHERE id = ?", (now, raw_id))
                cursor.execute(
                    "INSERT INTO processing_log (feedback_id, raw_feedback_id, processing_stage, status, error_type, message) VALUES (?, ?, ?, ?, ?, ?)",
                    (feedback_id, raw_id, "cleaning", "failed", type(e).__name__, str(e))
                )
        conn.commit()
            
    logger.info(f"Cleaning complete. Cleaned: {cleaned_count}, Errors: {error_count}")
    return cleaned_count, error_count
