"""
Voice of Interns™ — Validation Engine
Validates raw feedback records without modifying the raw data.
"""
import logging
import sqlite3
from typing import Dict, Any, List, Tuple
from pathlib import Path
from datetime import datetime

from database.db import get_connection
from database.repository import (
    get_pending_feedback,
    update_raw_processing_status,
    insert_processing_log
)

logger = logging.getLogger("voi.ingestion.validator")

RATING_FIELDS = [
    "trainer_rating", "session_rating", "practical_examples_rating",
    "communication_rating", "doubt_clarification_rating", "overall_satisfaction_rating"
]

BOOLEAN_FIELDS = [
    "session_understandable", "attend_same_trainer_again"
]

REQUIRED_FIELDS = [
    "timestamp", "intern_id", "session_name", "trainer_name", "session_date"
]

def validate_date(date_str: str) -> bool:
    if not date_str:
        return False
    # Simple check for YYYY-MM-DD or datetime
    return True # Deeper parsing happens in cleaning phase

def validate_record(record: sqlite3.Row) -> List[str]:
    """Returns a list of validation error messages."""
    errors = []
    
    # 1. Missing Required
    for f in REQUIRED_FIELDS:
        if not record[f] or str(record[f]).strip() == "":
            errors.append(f"Missing required field: {f}")
            
    # 2. Invalid Ratings
    for f in RATING_FIELDS:
        val = record[f]
        if val:
            val_str = str(val).strip()
            try:
                num = float(val_str)
                if not (1 <= num <= 5):
                    errors.append(f"Invalid rating for {f}: '{val}'")
            except ValueError:
                errors.append(f"Invalid rating for {f}: '{val}'")
                
    # 3. Invalid Booleans
    for f in BOOLEAN_FIELDS:
        val = record[f]
        if val:
            val_str = str(val).strip().lower()
            if val_str not in ["yes", "no", "1", "0", "true", "false", "maybe", "1.0", "0.0"]:
                try:
                    num = float(val_str)
                    if not (1 <= num <= 5):
                        errors.append(f"Invalid boolean value for {f}: '{val}'")
                except ValueError:
                    errors.append(f"Invalid boolean value for {f}: '{val}'")
                
    # 4. Empty feedback text
    text_fields = ["liked_most", "improvement_feedback", "suggestions_text", "topics_to_learn"]
    has_text = any(str(record[f]).strip() for f in text_fields if record[f])
    if not has_text:
        errors.append("Empty feedback (no analytical text provided)")
        
    # 5. Duplicate
    if record["is_duplicate"]:
        errors.append("Record marked as duplicate source")
        
    return errors

def run_validation(limit: int = None, db_path: Path = None, return_details: bool = False) -> Any:
    """
    Run validation on pending feedback_raw records.
    Returns (validated_count, invalid_count) by default,
    or (validated_count, invalid_count, invalid_records, failure_reasons) if return_details=True.
    """
    pending = get_pending_feedback(limit=limit, db_path=db_path)
    if not pending:
        logger.info("No pending feedback to validate.")
        return (0, 0, [], {}) if return_details else (0, 0)
        
    validated_count = 0
    invalid_count = 0
    invalid_records: list[dict] = []
    failure_reasons: dict[str, int] = {}
    
    logger.info(f"Validating {len(pending)} pending records.")
    
    with get_connection(db_path) as conn:
        cursor = conn.cursor()
        now = datetime.utcnow().isoformat()
        
        for row in pending:
            raw_id = row["id"]
            feedback_id = row["feedback_id"]
            
            errors = validate_record(row)
            
            if errors:
                validation_status = "invalid"
                invalid_count += 1
                
                # Categorize error reasons
                for err in errors:
                    category = "Other Validation Error"
                    if "Missing required field" in err:
                        category = "Missing Field"
                    elif "Invalid rating" in err:
                        category = "Invalid Rating"
                    elif "Invalid boolean" in err:
                        category = "Invalid Boolean"
                    elif "Empty feedback" in err:
                        category = "Missing Feedback"
                    elif "duplicate" in err.lower():
                        category = "Duplicate Source"
                    
                    failure_reasons[category] = failure_reasons.get(category, 0) + 1

                    cursor.execute(
                        "INSERT INTO processing_log (feedback_id, raw_feedback_id, processing_stage, status, error_type, message) VALUES (?, ?, ?, ?, ?, ?)",
                        (feedback_id, raw_id, "validation", "failed", "validation_error", err)
                    )
                    
                invalid_records.append({
                    "feedback_id": feedback_id,
                    "row_number": row["source_row_number"],
                    "intern_id": row["intern_id"],
                    "intern_name": row["intern_name"],
                    "session_name": row["session_name"],
                    "trainer_name": row["trainer_name"],
                    "errors": "; ".join(errors)
                })

                cursor.execute(
                    "INSERT INTO processing_log (feedback_id, raw_feedback_id, processing_stage, status, message) VALUES (?, ?, ?, ?, ?)",
                    (feedback_id, raw_id, "validation", "completed_with_errors", f"Validation failed with {len(errors)} errors.")
                )
                cursor.execute(
                    "UPDATE feedback_raw SET processing_status = 'validated', validation_status = 'invalid', updated_at = ? WHERE id = ?",
                    (now, raw_id)
                )
                
            else:
                validated_count += 1
                validation_status = "valid"
                cursor.execute(
                    "INSERT INTO processing_log (feedback_id, raw_feedback_id, processing_stage, status, message) VALUES (?, ?, ?, ?, ?)",
                    (feedback_id, raw_id, "validation", "completed", "Validation passed cleanly.")
                )
                cursor.execute(
                    "UPDATE feedback_raw SET processing_status = 'validated', validation_status = 'valid', updated_at = ? WHERE id = ?",
                    (now, raw_id)
                )
        conn.commit()
            
    logger.info(f"Validation complete. Valid: {validated_count}, Invalid/Warnings: {invalid_count}")
    if return_details:
        return validated_count, invalid_count, invalid_records, failure_reasons
    return validated_count, invalid_count

