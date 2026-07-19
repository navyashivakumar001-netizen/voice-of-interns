# services/complaint_service.py
"""
Voice of Interns™ — Complaint Detection Service
Implements rule‑based complaint detection using keyword dictionaries defined in
config.categories.COMPLAINT_CATEGORIES.
The service is modular so it can be swapped for an ML model later.
"""

import logging
from datetime import datetime
from pathlib import Path
from typing import List, Tuple

from config.categories import COMPLAINT_CATEGORIES
from database.repository import insert_complaint, get_processed_feedback_by_id
from database.db import get_connection

logger = logging.getLogger("voi.services.complaint")


def _detect_complaints(text: str) -> List[Tuple[str, str]]:
    """Return a list of (category, matched_keyword) found in *text*.
    Simple case‑insensitive substring matching.
    """
    matches: List[Tuple[str, str]] = []
    lowered = text.lower()
    for category, keywords in COMPLAINT_CATEGORIES.items():
        for kw in keywords:
            if kw.lower() in lowered:
                matches.append((category, kw))
                break  # one match per category is enough
    return matches


def run_complaint_detection(db_path: Path = None) -> Tuple[int, int]:
    """Detect complaints for all processed feedback that lacks entries.

    Returns ``(detected_count, error_count)``.
    """
    # Fetch processed feedback IDs without a complaint entry
    with get_connection(db_path) as conn:
        conn.row_factory = lambda c, r: {col[0]: r[idx] for idx, col in enumerate(c.description)}
        cur = conn.cursor()
        cur.execute(
            """
            SELECT fp.id, fp.feedback_id, fp.combined_feedback_clean
            FROM feedback_processed fp
            LEFT JOIN complaints c ON fp.id = c.processed_feedback_id
            WHERE c.id IS NULL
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
            matches = _detect_complaints(text)
            for category, keyword in matches:
                insert_complaint(
                    {
                        "feedback_id": fid,
                        "processed_feedback_id": pid,
                        "complaint_category": category,
                        "evidence_text": text,
                        "matched_pattern": keyword,
                        "confidence_score": 1.0,
                        "detection_method": "rule_based",
                        "detector_version": "1.0",
                        "analyzer_version": "1.0",
                        "detected_at": datetime.utcnow().isoformat(),
                    },
                    db_path,
                )
                detected += 1
        except Exception as e:
            errors += 1
            logger.error(f"Complaint detection failed for feedback {fid}: {e}")

    logger.info(f"Complaint detection completed – new: {detected}, errors: {errors}")
    return detected, errors
