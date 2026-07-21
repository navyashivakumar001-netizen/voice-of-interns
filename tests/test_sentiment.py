"""
Tests for Sentiment Analysis Engine.
"""
import pytest
import sqlite3
from pathlib import Path

from database.db import initialize_database, get_connection
from database.repository import insert_processed_feedback, insert_raw_feedback
from analytics.sentiment_analyzer import RuleBasedSentimentAnalyzer, run_sentiment_analysis

def test_rule_based_analyzer():
    analyzer = RuleBasedSentimentAnalyzer()
    
    label, score, conf = analyzer.analyze("This was a great and excellent session")
    assert label == "Positive"
    assert score > 0
    
    label, score, conf = analyzer.analyze("The session was bad and terrible and difficult")
    assert label == "Negative"
    assert score < 0
    
    label, score, conf = analyzer.analyze("It was okay")
    assert label == "Neutral"
    assert score == 0.0

@pytest.fixture
def db_path(tmp_path: Path):
    test_db = tmp_path / "test_sentiment.db"
    initialize_database(test_db)
    return test_db

def test_run_sentiment_analysis(db_path: Path):
    # Insert dummy processed record
    processed = {
        "feedback_id": "FB-123",
        "raw_feedback_id": 1,
        "timestamp": "2026-01-01 10:00:00",
        "intern_name": "Test",
        "intern_id": "VOI001",
        "email": "t@t.com",
        "college": "C",
        "batch": "B",
        "session_name": "S",
        "trainer_name": "T",
        "session_date": "2026-01-01",
        
        "trainer_rating": 5,
        "session_rating": 5,
        "practical_examples_rating": 5,
        "communication_rating": 5,
        "doubt_clarification_rating": 5,
        "overall_satisfaction_rating": 5,
        
        "session_understandable": 1,
        "attend_same_trainer_again": 1,
        
        "liked_most_clean": "great session",
        "improvement_feedback_clean": "",
        "suggestions_text_clean": "",
        "topics_to_learn_clean": "",
        
        "combined_feedback_clean": "great session",
        "processed_at": "2026-01-01T00:00:00",
        "processing_version": "1.0",
        "processing_status": "completed"
    }
    
    # Insert dummy raw record to satisfy FK
    raw_record = {
        "feedback_id": "FB-123",
        "feedback_hash": "hash",
        "source_type": "test",
        "source_reference": "test",
        "source_row_number": 1,
        "processing_status": "cleaned",
        "validation_status": "valid",
        "is_duplicate": 0,
        "imported_at": "2026-01-01T00:00:00",
        "updated_at": "2026-01-01T00:00:00",
        "timestamp": "2026-01-01 10:00:00",
        "intern_id": "VOI001",
        "session_name": "S",
        "trainer_name": "T",
        "session_date": "2026-01-01"
    }
    raw_id = insert_raw_feedback(raw_record, db_path)
    processed["raw_feedback_id"] = raw_id
    
    insert_processed_feedback(processed, db_path)
    
    analyzed, errors = run_sentiment_analysis(db_path=db_path)
    assert analyzed == 1
    assert errors == 0
    
    with get_connection(db_path) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM sentiment_results")
        res = cursor.fetchone()
        
        assert res["feedback_id"] == "FB-123"
        assert res["sentiment"] == "positive"
        assert res["analyzer_version"] == "rule_based_v1"
        assert res["sentiment_score"] > 0
