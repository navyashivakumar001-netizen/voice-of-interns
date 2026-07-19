"""
Tests for the Data Cleaning Engine.
"""
import pytest
import sqlite3
from pathlib import Path

from database.db import initialize_database, get_connection
from database.repository import insert_raw_feedback, update_raw_processing_status
from cleaning.cleaner import (
    clean_whitespace, clean_analytical_text, normalize_boolean, normalize_rating, run_cleaning
)

def test_normalization_functions():
    assert clean_whitespace("   hello   world  ") == "hello world"
    assert clean_analytical_text("   Hello   World  ") == "hello world"
    
    assert normalize_boolean("Yes") == 1
    assert normalize_boolean("NO") == 0
    assert normalize_boolean("invalid") is None
    
    assert normalize_rating(" 4 ") == 4
    assert normalize_rating("6") is None
    assert normalize_rating("abc") is None

@pytest.fixture
def db_path(tmp_path: Path):
    test_db = tmp_path / "test_clean.db"
    initialize_database(test_db)
    return test_db

def test_run_cleaning(db_path: Path):
    # Insert a dummy record directly
    raw_record = {
        "feedback_id": "FB-1234567890ab",
        "feedback_hash": "1234567890abcdef",
        "source_type": "test",
        "source_reference": "test",
        "source_row_number": 1,
        "processing_status": "validated", # Required to be picked up
        "validation_status": "invalid",
        "is_duplicate": 0,
        "imported_at": "2026-01-01T00:00:00",
        "updated_at": "2026-01-01T00:00:00",
        
        "timestamp": "2026-01-01 10:00:00",
        "intern_name": "Test User",
        "intern_id": "voi001",
        "email": "test@test.com",
        "college": "Test College",
        "batch": "Data Analytics",
        "session_name": "SQL",
        "trainer_name": "John Doe",
        "session_date": "2026-01-01",
        
        "trainer_rating": " 5 ",
        "session_rating": "6", # Invalid rating
        "practical_examples_rating": "",
        "communication_rating": "4",
        "doubt_clarification_rating": "3",
        "overall_satisfaction_rating": "5",
        
        "session_understandable": "yes ",
        "attend_same_trainer_again": "no",
        
        "liked_most": "  Great session  ",
        "improvement_feedback": "None",
        "suggestions_text": "",
        "topics_to_learn": " Python "
    }
    
    raw_id = insert_raw_feedback(raw_record, db_path)
    # Manually update to validated
    update_raw_processing_status(raw_id, "validated", db_path=db_path)
    
    cleaned, errors = run_cleaning(db_path=db_path)
    assert cleaned == 1
    assert errors == 0
    
    with get_connection(db_path) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM feedback_processed")
        processed = cursor.fetchone()
        
        assert processed["intern_id"] == "VOI001"
        assert processed["trainer_rating"] == 5
        assert processed["session_rating"] is None # "6" became None
        assert processed["session_understandable"] == 1
        assert processed["attend_same_trainer_again"] == 0
        
        assert processed["liked_most_clean"] == "great session"
        assert processed["topics_to_learn_clean"] == "python"
        assert processed["combined_feedback_clean"] == "great session . none . python"
