"""
Voice of Interns™ — Sentiment Service
Implements VADER sentiment analysis on processed feedback and stores results.
"""

import logging
from pathlib import Path
from datetime import datetime

from nltk.sentiment import SentimentIntensityAnalyzer

from database.db import get_connection
from database.repository import insert_sentiment_result, get_processed_feedback_by_id

logger = logging.getLogger("voi.services.sentiment")

def _get_analyzer() -> SentimentIntensityAnalyzer:
    """Return a VADER SentimentIntensityAnalyzer, downloading resources if needed."""
    try:
        return SentimentIntensityAnalyzer()
    except LookupError:
        import nltk
        nltk.download("vader_lexicon", quiet=True)
        return SentimentIntensityAnalyzer()

def run_sentiment_analysis(db_path: Path = None) -> tuple[int, int]:
    """Run sentiment analysis on all processed feedback lacking a sentiment entry.

    Returns a tuple ``(analyzed_count, error_count)``.
    """
    analyzer = _get_analyzer()
    analyzer_name = "vader"
    analyzer_version = "1.0"

    with get_connection(db_path) as conn:
        conn.row_factory = lambda c, r: {col[0]: r[idx] for idx, col in enumerate(c.description)}
        cur = conn.cursor()
        cur.execute(
            """
            SELECT fp.id AS processed_id, fp.feedback_id, fp.combined_feedback_clean
            FROM feedback_processed fp
            LEFT JOIN sentiment_results sr
                ON fp.id = sr.processed_feedback_id
                AND sr.analyzer_name = ?
                AND sr.analyzer_version = ?
            WHERE sr.id IS NULL
            """,
            (analyzer_name, analyzer_version),
        )
        rows = cur.fetchall()

    if not rows:
        logger.info("No new records require sentiment analysis.")
        return 0, 0

    analyzed = 0
    errors = 0
    for row in rows:
        processed_id = row["processed_id"]
        feedback_id = row["feedback_id"]
        text = row.get("combined_feedback_clean", "") or ""
        try:
            scores = analyzer.polarity_scores(text)
            compound = scores["compound"]
            if compound >= 0.05:
                label = "positive"
            elif compound <= -0.05:
                label = "negative"
            else:
                label = "neutral"
            confidence = abs(compound)

            insert_sentiment_result(
                {
                    "processed_feedback_id": processed_id,
                    "feedback_id": feedback_id,
                    "text_field": text,
                    "sentiment": label,
                    "sentiment_score": compound,
                    "confidence_score": confidence,
                    "analysis_method": analyzer_name,
                    "model_version": "",
                    "analyzer_version": analyzer_version,
                    "analyzer_name": analyzer_name,
                    "analyzed_at": datetime.utcnow().isoformat(),
                },
                db_path,
            )
            analyzed += 1
        except Exception as e:
            errors += 1
            logger.error(f"Sentiment analysis failed for feedback {feedback_id}: {e}")

    logger.info(f"Sentiment analysis completed – new: {analyzed}, errors: {errors}")
    return analyzed, errors
