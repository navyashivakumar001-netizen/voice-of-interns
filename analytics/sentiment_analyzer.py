"""
Voice of Interns™ — Sentiment Analysis Engine
Modular architecture for sentiment classification.
"""
import logging
import sqlite3
from abc import ABC, abstractmethod
from typing import Dict, Any, Tuple
from pathlib import Path

from database.db import get_connection
from database.repository import insert_sentiment_result, insert_processing_log

logger = logging.getLogger("voi.analytics.sentiment")

class SentimentAnalyzerInterface(ABC):
    """Base interface for all sentiment analyzers."""
    
    @property
    @abstractmethod
    def version(self) -> str:
        pass

    @abstractmethod
    def analyze(self, text: str) -> Tuple[str, float, float]:
        """
        Analyze text and return (sentiment_label, sentiment_score, confidence_score)
        sentiment_label: 'Positive', 'Neutral', 'Negative'
        sentiment_score: -1.0 to 1.0
        confidence_score: 0.0 to 1.0
        """
        pass

class RuleBasedSentimentAnalyzer(SentimentAnalyzerInterface):
    """
    Version 1: Explainable rule-based sentiment engine.
    Uses positive/negative dictionaries to assign basic sentiment.
    """
    
    @property
    def version(self) -> str:
        return "rule_based_v1"
        
    def __init__(self):
        self.pos_words = {
            "good", "great", "excellent", "awesome", "amazing", "helpful", "clear",
            "perfect", "loved", "nice", "interactive", "informative", "best", "brilliant", "understand"
        }
        self.neg_words = {
            "bad", "terrible", "poor", "boring", "confusing", "fast", "slow",
            "worst", "hard", "difficult", "unclear", "issue", "problem", "lack"
        }
        
    def analyze(self, text: str) -> Tuple[str, float, float]:
        if not text or not str(text).strip():
            return "Neutral", 0.0, 1.0
            
        words = str(text).lower().split()
        pos_hits = sum(1 for w in words if w in self.pos_words)
        neg_hits = sum(1 for w in words if w in self.neg_words)
        
        total_hits = pos_hits + neg_hits
        if total_hits == 0:
            return "Neutral", 0.0, 0.5
            
        score = (pos_hits - neg_hits) / total_hits
        confidence = min(1.0, 0.5 + (total_hits * 0.1))
        
        if score > 0.2:
            label = "Positive"
        elif score < -0.2:
            label = "Negative"
        else:
            label = "Neutral"
            
        return label, score, confidence

def run_sentiment_analysis(db_path: Path = None) -> Tuple[int, int]:
    """
    Run the sentiment analyzer on processed feedback that doesn't have results yet.
    Returns (analyzed_count, error_count)
    """
    analyzer = RuleBasedSentimentAnalyzer()
    
    with get_connection(db_path) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # We find processed feedback IDs that DO NOT have a sentiment result for THIS version
        # Or simply do a LEFT JOIN to find missing
        cursor.execute("""
            SELECT fp.id as processed_id, fp.feedback_id, fp.combined_feedback_clean
            FROM feedback_processed fp
            LEFT JOIN sentiment_results sr 
              ON fp.feedback_id = sr.feedback_id 
              AND sr.analyzer_version = ?
            WHERE sr.id IS NULL
        """, (analyzer.version,))
        
        records = cursor.fetchall()
        
    if not records:
        logger.info("No records require sentiment analysis.")
        return 0, 0
        
    analyzed_count = 0
    error_count = 0
    
    logger.info(f"Running sentiment analysis on {len(records)} records using {analyzer.version}")
    
    for row in records:
        f_id = row["feedback_id"]
        processed_id = row["processed_id"]
        text = row["combined_feedback_clean"]
        
        try:
            label, score, conf = analyzer.analyze(text)
            
            insert_sentiment_result({
                "processed_feedback_id": processed_id,
                "feedback_id": f_id,
                "text_field": text or "",
                "sentiment": label.lower(),
                "sentiment_score": score,
                "confidence_score": conf,
                "analysis_method": analyzer.version,
                "model_version": "",
                "analyzer_version": analyzer.version,
            }, db_path)
            
            analyzed_count += 1
            
        except Exception as e:
            error_count += 1
            logger.error(f"Error analyzing sentiment for {f_id}: {e}")
            insert_processing_log({
                "feedback_id": f_id,
                "processing_stage": "sentiment_analysis",
                "status": "failed",
                "error_type": type(e).__name__,
                "message": str(e)
            }, db_path)
            
    logger.info(f"Sentiment analysis complete. Analyzed: {analyzed_count}, Errors: {error_count}")
    return analyzed_count, error_count

