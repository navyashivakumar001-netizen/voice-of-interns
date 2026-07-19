"""
Tests for the CSV Import Engine and Validation Engine.
"""
import pytest
import sqlite3
import csv
from pathlib import Path

from database.db import initialize_database, get_connection
from ingestion.csv_loader import load_csv, generate_fingerprint
from ingestion.validator import run_validation

@pytest.fixture
def db_path(tmp_path: Path):
    test_db = tmp_path / "test.db"
    initialize_database(test_db)
    return test_db

@pytest.fixture
def sample_csv(tmp_path: Path):
    csv_path = tmp_path / "test_feedback.csv"
    with open(csv_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        # Headers
        writer.writerow([
            "timestamp", "intern_name", "intern_id", "email", "college", "batch",
            "session_name", "trainer_name", "session_date", "trainer_rating",
            "session_rating", "practical_examples_rating", "communication_rating",
            "doubt_clarification_rating", "overall_satisfaction_rating",
            "session_understandable", "would_attend_again", "what_liked_most",
            "what_could_be_improved", "suggestions", "topics_to_learn_next"
        ])
        # Row 1 - Valid
        writer.writerow([
            "2026-04-20 19:52:00", "Pavithra Patel", "VOI033", "p@example.com", "VIT", "Data Analytics",
            "SQL Fundamentals", "Ananya Iyer", "2026-04-20", "4",
            "5", "5", "5", "4", "5", "Yes", "Yes", "Great", "", "More projects", "Data Science"
        ])
        # Row 2 - Invalid rating ("6")
        writer.writerow([
            "2026-04-21 10:00:00", "John Doe", "VOI034", "j@example.com", "VIT", "Data Analytics",
            "SQL Fundamentals", "Ananya Iyer", "2026-04-20", "6",
            "5", "5", "5", "4", "5", "Yes", "Yes", "Great", "", "", ""
        ])
        # Row 3 - Exact duplicate of Row 1 to test intra-file duplicate handling
        writer.writerow([
            "2026-04-20 19:52:00", "Pavithra Patel", "VOI033", "p@example.com", "VIT", "Data Analytics",
            "SQL Fundamentals", "Ananya Iyer", "2026-04-20", "4",
            "5", "5", "5", "4", "5", "Yes", "Yes", "Great", "", "More projects", "Data Science"
        ])
    return csv_path

def test_load_csv(db_path: Path, sample_csv: Path):
    inserted, skipped, errors = load_csv(sample_csv, db_path)
    
    assert inserted == 2 # Duplicate feedback_id is skipped
    assert skipped == 1
    assert errors == 0
    
    with get_connection(db_path) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM feedback_raw ORDER BY id")
        rows = cursor.fetchall()
        assert len(rows) == 2
        
        # Second row should have preserved "6" rating
        assert rows[1]["trainer_rating"] == "6"

def test_run_validation(db_path: Path, sample_csv: Path):
    load_csv(sample_csv, db_path)
    valid, invalid = run_validation(db_path=db_path)
    
    # Row 1 is valid. Row 2 is invalid (rating 6). Row 3 was skipped.
    assert valid == 1
    assert invalid == 1
    
    with get_connection(db_path) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # Check validation status in DB
        cursor.execute("SELECT validation_status FROM feedback_raw ORDER BY id")
        statuses = [row[0] for row in cursor.fetchall()]
        assert statuses == ["valid", "invalid"]
        
        # Check processing logs
        cursor.execute("SELECT message FROM processing_log WHERE processing_stage='validation' AND status='failed'")
        logs = [row[0] for row in cursor.fetchall()]
        assert any("Invalid rating" in msg and "'6'" in msg for msg in logs)
