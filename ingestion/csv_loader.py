"""
Voice of Interns™ — CSV Import Engine
Handles loading, validating, and ingesting raw feedback from CSV.
"""
import csv
import hashlib
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Tuple

from config.settings import RAW_DATA_DIR
from config.categories import COLUMN_NAME_MAP, REQUIRED_COLUMNS
from database.db import get_connection
from database.repository import (
    insert_raw_feedback, 
    insert_processing_log, 
    DuplicateFeedbackError,
    feedback_exists
)

logger = logging.getLogger("voi.ingestion.csv_loader")

# Global mapping for enterprise CSV schema to canonical column names
ENTERPRISE_COLUMN_MAP = {
    "timestamp": "session_date",
    "session_name": "course",
    "session_rating": "overall_rating",
    "practical_examples_rating": "practical_rating",
    "doubt_clarification_rating": "communication_rating",
    "overall_satisfaction_rating": "overall_rating",
    "session_understandable": "content_rating",
    "would_attend_again": "would_recommend",
    "what_liked_most": "feedback_text",
    "what_could_be_improved": "feedback_text",
    "suggestions": "feedback_text",
    "topics_to_learn_next": "future_interest",
}


DB_COLUMN_MAP = {
    "would_attend_again": "attend_same_trainer_again",
    "what_liked_most": "liked_most",
    "what_could_be_improved": "improvement_feedback",
    "suggestions": "suggestions_text",
    "topics_to_learn_next": "topics_to_learn"
}

def generate_fingerprint(row: Dict[str, str]) -> str:
    """Generate a stable SHA-256 hash from source identifying fields."""
    components = [
        row.get("timestamp", "").strip(),
        row.get("intern_id", "").strip().upper(),
        row.get("session_name", "").strip().lower(),
        row.get("trainer_name", "").strip().lower(),
        row.get("session_date", "").strip()
    ]
    raw_str = "|".join(components)
    return hashlib.sha256(raw_str.encode('utf-8')).hexdigest()

def normalize_headers(raw_headers: list[str]) -> list[str]:
    """Normalize messy CSV headers to canonical names.
    Handles both standard form headers and enterprise schema headers.
    """
# Enterprise column map is defined at module level
    # First, detect if any enterprise column is present
    if any(h in ENTERPRISE_COLUMN_MAP for h in raw_headers):
        # Map enterprise columns to canonical equivalents
        mapped = [ENTERPRISE_COLUMN_MAP.get(h, h) for h in raw_headers]
    else:
        mapped = raw_headers
    # Apply existing column name map (Google‑Form cleanup)
    canonical_headers = []
    for h in mapped:
        clean_h = h.strip().lower()
        canonical_headers.append(COLUMN_NAME_MAP.get(clean_h, clean_h))
    return canonical_headers

def map_to_db_record(canonical_row: Dict[str, str], source_ref: str, row_num: int) -> Dict[str, Any]:
    """Map a canonical CSV row to the database feedback_raw schema."""
    # Ensure fallbacks for enterprise schema fields
    session_name = canonical_row.get("session_name") or canonical_row.get("course") or ""
    session_date = canonical_row.get("session_date") or ""
    timestamp = canonical_row.get("timestamp") or session_date or ""
    intern_id = canonical_row.get("intern_id") or ""
    trainer_name = canonical_row.get("trainer_name") or canonical_row.get("trainer") or ""

    # Build row copy with normalized field fallbacks
    row_copy = dict(canonical_row)
    row_copy["session_name"] = session_name
    row_copy["session_date"] = session_date
    row_copy["timestamp"] = timestamp
    row_copy["intern_id"] = intern_id
    row_copy["trainer_name"] = trainer_name

    # Ratings fallbacks
    if "session_rating" not in row_copy or not row_copy["session_rating"]:
        row_copy["session_rating"] = canonical_row.get("overall_rating", "")
    if "overall_satisfaction_rating" not in row_copy or not row_copy["overall_satisfaction_rating"]:
        row_copy["overall_satisfaction_rating"] = canonical_row.get("overall_rating", "")
    if "practical_examples_rating" not in row_copy or not row_copy["practical_examples_rating"]:
        row_copy["practical_examples_rating"] = canonical_row.get("practical_rating", "")
    if "communication_rating" not in row_copy or not row_copy["communication_rating"]:
        row_copy["communication_rating"] = canonical_row.get("communication_rating", "")
    if "doubt_clarification_rating" not in row_copy or not row_copy["doubt_clarification_rating"]:
        row_copy["doubt_clarification_rating"] = canonical_row.get("communication_rating", "")

    # Booleans & Text fallbacks
    if "session_understandable" not in row_copy or not row_copy["session_understandable"]:
        row_copy["session_understandable"] = canonical_row.get("content_rating", "")
    if "would_attend_again" not in row_copy or not row_copy["would_attend_again"]:
        row_copy["would_attend_again"] = canonical_row.get("would_recommend", "")
    if "what_liked_most" not in row_copy or not row_copy["what_liked_most"]:
        row_copy["what_liked_most"] = canonical_row.get("feedback_text", "")
    if "what_could_be_improved" not in row_copy or not row_copy["what_could_be_improved"]:
        row_copy["what_could_be_improved"] = canonical_row.get("feedback_text", "")
    if "suggestions" not in row_copy or not row_copy["suggestions"]:
        row_copy["suggestions"] = canonical_row.get("feedback_text", "")
    if "topics_to_learn_next" not in row_copy or not row_copy["topics_to_learn_next"]:
        row_copy["topics_to_learn_next"] = canonical_row.get("future_interest", "")

    feedback_hash = generate_fingerprint(row_copy)
    feedback_id = f"FB-{feedback_hash[:12]}"
    
    now = datetime.utcnow().isoformat()
    
    record = {
        "feedback_id": feedback_id,
        "feedback_hash": feedback_hash,
        "source_type": "csv",
        "source_reference": source_ref,
        "source_row_number": row_num,
        "processing_status": "pending",
        "validation_status": "not_validated",
        "is_duplicate": 0,
        "imported_at": now,
        "updated_at": now
    }
    
    for col in REQUIRED_COLUMNS:
        db_col = DB_COLUMN_MAP.get(col, col)
        record[db_col] = row_copy.get(col, "")
        
    return record

def load_csv(file_path: Path, db_path: Path = None, return_details: bool = False) -> Any:
    """
    Load feedback from CSV into the feedback_raw table.
    Returns (inserted_count, skipped_duplicates, error_count) by default,
    or (inserted_count, skipped_duplicates, error_count, duplicate_rows) if return_details=True.
    """
    if not file_path.exists():
        logger.error(f"CSV file not found: {file_path}")
        return (0, 0, 1, []) if return_details else (0, 0, 1)
        
    inserted = 0
    skipped = 0
    errors = 0
    duplicate_rows: list[dict] = []
    
    # We will track hashes seen in THIS specific file import run
    # to correctly flag the intentional duplicates from the sample CSV.
    seen_hashes_in_run = set()
    
    logger.info(f"Starting CSV import from {file_path.name}")
    
    try:
        with open(file_path, 'r', encoding='utf-8-sig') as f:
            # Read first line to get headers
            reader = csv.reader(f)
            raw_headers = next(reader)
            canonical_headers = normalize_headers(raw_headers)
            
            # Determine effective header set: canonical plus any required columns satisfied by enterprise mapping
            effective_headers = set(canonical_headers)
            # If any enterprise column was present, add the original required names that map to present columns
            for src, tgt in ENTERPRISE_COLUMN_MAP.items():
                if tgt in effective_headers:
                    effective_headers.add(src)
            
            # Check for missing required columns (allow enterprise-mapped columns)
            missing = [c for c in REQUIRED_COLUMNS if c not in effective_headers]
            if missing:
                logger.error(f"CSV missing required columns: {missing}")
                raise ValueError(f"Missing required columns: {missing}")
            
            # Pre-fetch existing feedback_ids for O(1) in-memory check
            with get_connection(db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT feedback_id FROM feedback_raw")
                existing_db_ids = set(row[0] for row in cursor.fetchall())

            # Now read rows using the normalized header list
            dict_reader = csv.DictReader(f, fieldnames=canonical_headers)
            
            with get_connection(db_path) as conn:
                cursor = conn.cursor()
                for i, row in enumerate(dict_reader, start=2): # start=2 for header offset
                    try:
                        # Alias enterprise-mapped columns back to original required names for downstream processing
                        for src, tgt in ENTERPRISE_COLUMN_MAP.items():
                            if src not in row and tgt in row:
                                row[src] = row[tgt]
                        record = map_to_db_record(row, file_path.name, i)
                        f_hash = record["feedback_hash"]
                        fb_id = record["feedback_id"]
                        
                        # If we've already seen this exact hash in this run, mark it as a duplicate row
                        if f_hash in seen_hashes_in_run:
                            record["is_duplicate"] = 1
                        
                        # Respect DB uniqueness for feedback_id
                        if fb_id in existing_db_ids:
                            skipped += 1
                            duplicate_rows.append({
                                "row_number": i,
                                "intern_id": row.get("intern_id", "N/A"),
                                "session_date": row.get("session_date", "N/A"),
                                "course": row.get("session_name", row.get("course", "N/A")),
                                "trainer_name": row.get("trainer_name", "N/A"),
                                "reason": "Existing record in DB (SHA-256 Fingerprint Match)",
                                "feedback_id": fb_id
                            })
                            cursor.execute(
                                "INSERT INTO processing_log (feedback_id, processing_stage, status, message) VALUES (?, ?, ?, ?)",
                                (fb_id, "ingestion", "skipped", f"Skipped duplicate feedback_id from row {i}")
                            )
                            continue
                            
                        if record["is_duplicate"] == 1:
                            skipped += 1
                            duplicate_rows.append({
                                "row_number": i,
                                "intern_id": row.get("intern_id", "N/A"),
                                "session_date": row.get("session_date", "N/A"),
                                "course": row.get("session_name", row.get("course", "N/A")),
                                "trainer_name": row.get("trainer_name", "N/A"),
                                "reason": "Duplicate within current CSV file run",
                                "feedback_id": fb_id
                            })
                            cursor.execute(
                                "INSERT INTO processing_log (feedback_id, processing_stage, status, message) VALUES (?, ?, ?, ?)",
                                (fb_id, "ingestion", "skipped", f"Skipped duplicate row within file at row {i}")
                            )
                            continue

                        # Insert into feedback_raw
                        cols = list(record.keys())
                        placeholders = ", ".join(["?"] * len(cols))
                        sql_ins = f"INSERT INTO feedback_raw ({', '.join(cols)}) VALUES ({placeholders})"
                        cursor.execute(sql_ins, tuple(record[c] for c in cols))
                        raw_id = cursor.lastrowid

                        seen_hashes_in_run.add(f_hash)
                        existing_db_ids.add(fb_id)
                        inserted += 1
                        
                        cursor.execute(
                            "INSERT INTO processing_log (feedback_id, raw_feedback_id, processing_stage, status, message) VALUES (?, ?, ?, ?, ?)",
                            (fb_id, raw_id, "ingestion", "completed", f"Imported successfully from row {i}")
                        )
                        
                    except (DuplicateFeedbackError, sqlite3.IntegrityError) as e:
                        skipped += 1
                        duplicate_rows.append({
                            "row_number": i,
                            "intern_id": row.get("intern_id", "N/A"),
                            "session_date": row.get("session_date", "N/A"),
                            "course": row.get("session_name", row.get("course", "N/A")),
                            "trainer_name": row.get("trainer_name", "N/A"),
                            "reason": "Duplicate Feedback ID / Fingerprint Match",
                            "feedback_id": record.get("feedback_id", "N/A")
                        })
                        logger.warning(f"Duplicate feedback ID skipped at row {i}")
                    except Exception as e:
                        errors += 1
                        logger.error(f"Error importing row {i}: {e}")
                conn.commit()
                    
    except Exception as e:
        # Log full traceback for debugging
        logger.exception(f"Failed to read CSV {file_path.name}: {e}")
        errors += 1
        raise
        
    logger.info(f"CSV Import complete. Inserted: {inserted}, Skipped: {skipped}, Errors: {errors}")
    if return_details:
        return inserted, skipped, errors, duplicate_rows
    return inserted, skipped, errors

