# services/suggestion_service.py
"""
Voice of Interns™ — Suggestion Extraction Service
Rule‑based extraction using keyword dictionaries defined in
config.categories.SUGGESTION_CATEGORIES.
Designed for easy replacement with an ML model later.
"""

import logging
from datetime import datetime
from pathlib import Path
from typing import List, Tuple

from config.categories import SUGGESTION_CATEGORIES
from database.repository import insert_suggestion
from database.db import get_connection

logger = logging.getLogger("voi.services.suggestion")


def _extract_suggestions(text: str) -> List[Tuple[str, str]]:
    """Return a list of (category, matched_phrase) found in *text*.
    Simple case‑insensitive substring match; first match per category.
    """
    matches: List[Tuple[str, str]] = []
    lowered = text.lower()
    for category, phrases in SUGGESTION_CATEGORIES.items():
        for ph in phrases:
            if ph.lower() in lowered:
                matches.append((category, ph))
                break
    return matches


def run_suggestion_extraction(db_path: Path = None) -> Tuple[int, int]:
    """Detect suggestions for all processed feedback without entries.
    Returns ``(detected_count, error_count)``.
    """
    with get_connection(db_path) as conn:
        conn.row_factory = lambda c, r: {col[0]: r[idx] for idx, col in enumerate(c.description)}
        cur = conn.cursor()
        cur.execute(
            """
            SELECT fp.id, fp.feedback_id, fp.combined_feedback_clean
            FROM feedback_processed fp
            LEFT JOIN suggestions s ON fp.id = s.processed_feedback_id
            WHERE s.id IS NULL
            """
        )
        rows = cur.fetchall()

    detected = 0
    errors = 0
    for row in rows:
        pid = row["id"]
        fid = row["feedback_id"]
        text = row.get("combined_feedback_clean", "") or ""
        try:
            matches = _extract_suggestions(text)
            for category, phrase in matches:
                insert_suggestion(
                    {
                        "feedback_id": fid,
                        "processed_feedback_id": pid,
                        "original_suggestion": phrase,
                        "normalized_suggestion": category,
                        "evidence_text": text,
                        "confidence_score": 1.0,
                        "extraction_method": "rule_based",
                        "analyzer_version": "1.0",
                        "extracted_at": datetime.utcnow().isoformat(),
                    },
                    db_path,
                )
                detected += 1
        except Exception as e:
            errors += 1
            logger.error(f"Suggestion extraction failed for feedback {fid}: {e}")

    logger.info(f"Suggestion extraction completed – new: {detected}, errors: {errors}")
    return detected, errors
