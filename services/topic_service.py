# services/topic_service.py
"""
Voice of Interns™ — Topic Extraction Service
Extracts requested learning topics from feedback text using alias matching.
"""

import logging
from datetime import datetime
from pathlib import Path
from typing import List, Tuple, Optional

from config.categories import TOPIC_ALIASES
from database.repository import insert_topic_request
from database.db import get_connection

logger = logging.getLogger("voi.services.topic")


def _extract_topics(text: str) -> List[Tuple[str, str]]:
    """Return a list of (normalized_topic, matched_alias) found in *text*.

    Uses case-insensitive substring matching against TOPIC_ALIASES.
    """
    matches: List[Tuple[str, str]] = []
    seen: set = set()
    lowered = text.lower()
    for alias, canonical in TOPIC_ALIASES.items():
        if canonical not in seen and alias in lowered:
            matches.append((canonical, alias))
            seen.add(canonical)
    return matches


def run_topic_extraction(db_path: Optional[Path] = None) -> Tuple[int, int]:
    """Extract topics for all processed feedback lacking topic entries.

    Returns ``(extracted_count, error_count)``.
    """
    with get_connection(db_path) as conn:
        conn.row_factory = lambda c, r: {col[0]: r[idx] for idx, col in enumerate(c.description)}
        cur = conn.cursor()
        cur.execute(
            """
            SELECT fp.id, fp.feedback_id,
                   fp.topics_to_learn_clean,
                   fp.combined_feedback_clean
            FROM feedback_processed fp
            LEFT JOIN topic_requests tr ON fp.id = tr.processed_feedback_id
            WHERE tr.id IS NULL
            """
        )
        rows = cur.fetchall()

    extracted = 0
    errors = 0
    for row in rows:
        pid = row["id"]
        fid = row["feedback_id"]
        # Combine topics_to_learn and combined_feedback for broader matching
        topics_text = row.get("topics_to_learn_clean", "") or ""
        combined_text = row.get("combined_feedback_clean", "") or ""
        full_text = f"{topics_text} {combined_text}"
        try:
            matches = _extract_topics(full_text)
            for canonical, alias in matches:
                insert_topic_request(
                    {
                        "feedback_id": fid,
                        "processed_feedback_id": pid,
                        "original_topic_text": alias,
                        "normalized_topic": canonical,
                        "confidence_score": 1.0,
                        "extraction_method": "alias_match",
                        "analyzer_version": "1.0",
                        "extracted_at": datetime.utcnow().isoformat(),
                    },
                    db_path,
                )
                extracted += 1
        except Exception as e:
            errors += 1
            logger.error(f"Topic extraction failed for feedback {fid}: {e}")

    logger.info(f"Topic extraction completed – new: {extracted}, errors: {errors}")
    return extracted, errors
