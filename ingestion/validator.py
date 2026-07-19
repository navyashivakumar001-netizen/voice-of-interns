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
            if not val_str.isdigit() or not (1 <= int(val_str) <= 5):
                errors.append(f"Invalid rating for {f}: '{val}'")
                
    # 3. Invalid Booleans
    for f in BOOLEAN_FIELDS:
        val = record[f]
        if val:
            val_str = str(val).strip().lower()
            if val_str not in ["yes", "no", "1", "0", "true", "false"]:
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

def run_validation(limit: int = None, db_path: Path = None) -> Tuple[int, int]:
    """
    Run validation on pending feedback_raw records.
    Returns (validated_count, invalid_count).
    """
    pending = get_pending_feedback(limit=limit, db_path=db_path)
    if not pending:
        logger.info("No pending feedback to validate.")
        return 0, 0
        
    validated_count = 0
    invalid_count = 0
    
    logger.info(f"Validating {len(pending)} pending records.")
    
    for row in pending:
        raw_id = row["id"]
        feedback_id = row["feedback_id"]
        
        errors = validate_record(row)
        
        if errors:
            validation_status = "invalid"
            invalid_count += 1
            # Log all errors
            for err in errors:
                insert_processing_log({
                    "feedback_id": feedback_id,
                    "raw_feedback_id": raw_id,
                    "processing_stage": "validation",
                    "status": "failed",
                    "error_type": "validation_error",
                    "message": err
                }, db_path)
                
            # Log completion of validation phase with failed status
            insert_processing_log({
                "feedback_id": feedback_id,
                "raw_feedback_id": raw_id,
                "processing_stage": "validation",
                "status": "completed_with_errors",
                "message": f"Validation failed with {len(errors)} errors."
            }, db_path)
            
            # Since we just flag it, we leave processing_status as pending so cleaning can decide what to do
            # The prompt says: "Do NOT clean data. Store validation results... Continue processing if duplicates are found."
            # We'll set processing_status = 'validated' so the next phase can pick it up.
            update_raw_processing_status(raw_id, "validated", validation_status, db_path)
            
        else:
            validated_count += 1
            validation_status = "valid"
            insert_processing_log({
                "feedback_id": feedback_id,
                "raw_feedback_id": raw_id,
                "processing_stage": "validation",
                "status": "completed",
                "message": "Validation passed cleanly."
            }, db_path)
            update_raw_processing_status(raw_id, "validated", validation_status, db_path)
            
    logger.info(f"Validation complete. Valid: {validated_count}, Invalid/Warnings: {invalid_count}")
    return validated_count, invalid_count
