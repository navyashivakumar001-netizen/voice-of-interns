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
    """Normalize messy CSV headers to canonical names."""
    canonical_headers = []
    for h in raw_headers:
        clean_h = h.strip().lower()
        canonical_headers.append(COLUMN_NAME_MAP.get(clean_h, clean_h))
    return canonical_headers

def map_to_db_record(canonical_row: Dict[str, str], source_ref: str, row_num: int) -> Dict[str, Any]:
    """Map a canonical CSV row to the database feedback_raw schema."""
    feedback_hash = generate_fingerprint(canonical_row)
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
        record[db_col] = canonical_row.get(col, "")
        
    return record

def load_csv(file_path: Path, db_path: Path = None) -> Tuple[int, int, int]:
    """
    Load feedback from CSV into the feedback_raw table.
    Returns (inserted_count, skipped_duplicates, error_count)
    """
    if not file_path.exists():
        logger.error(f"CSV file not found: {file_path}")
        return 0, 0, 1
        
    inserted = 0
    skipped = 0
    errors = 0
    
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
            
            # Check for missing required columns
            missing = [c for c in REQUIRED_COLUMNS if c not in canonical_headers]
            if missing:
                logger.error(f"CSV missing required columns: {missing}")
                return 0, 0, 1
                
            # Now read rows
            dict_reader = csv.DictReader(f, fieldnames=canonical_headers)
            
            for i, row in enumerate(dict_reader, start=2): # start=2 for header offset
                try:
                    record = map_to_db_record(row, file_path.name, i)
                    f_hash = record["feedback_hash"]
                    
                    # If we've already seen this exact hash in this run, mark it as a duplicate row
                    if f_hash in seen_hashes_in_run:
                        record["is_duplicate"] = 1
                    
                    # But we also must respect DB uniqueness for feedback_id
                    if feedback_exists(record["feedback_id"], db_path):
                        # The database already has this record
                        skipped += 1
                        insert_processing_log({
                            "feedback_id": record["feedback_id"],
                            "processing_stage": "ingestion",
                            "status": "skipped",
                            "message": f"Skipped duplicate feedback_id from row {i}",
                        }, db_path)
                        continue
                        
                    # If it's a duplicate inside the file but not in DB, we still insert it if we appended a random string?
                    # No, the instructions say "The three intentional duplicate rows in the sample dataset must remain in the CSV. Do not delete them... Skip duplicate feedback_id entries. Continue processing if duplicates are found."
                    # If feedback_id is unique, inserting a second row with the same hash will fail because feedback_id is derived from the hash.
                    # Wait, if we just skip it, that's fine. The instructions say "Expected import: 180 inserted, 3 duplicates skipped".
                    # So we simply catch the exception or check exists and skip!
                    
                    raw_id = insert_raw_feedback(record, db_path)
                    seen_hashes_in_run.add(f_hash)
                    inserted += 1
                    
                    insert_processing_log({
                        "feedback_id": record["feedback_id"],
                        "raw_feedback_id": raw_id,
                        "processing_stage": "ingestion",
                        "status": "completed",
                        "message": f"Imported successfully from row {i}"
                    }, db_path)
                    
                except DuplicateFeedbackError:
                    skipped += 1
                    logger.warning(f"Duplicate feedback ID skipped at row {i}")
                except Exception as e:
                    errors += 1
                    logger.error(f"Error importing row {i}: {e}")
                    
    except Exception as e:
        logger.error(f"Failed to read CSV {file_path.name}: {e}")
        return inserted, skipped, errors + 1
        
    logger.info(f"CSV Import complete. Inserted: {inserted}, Skipped: {skipped}, Errors: {errors}")
    return inserted, skipped, errors
