"""
Tests for the database connection and initialization logic.
"""
import pytest
import sqlite3
from pathlib import Path
from database.db import get_connection, initialize_database, get_database_path

def test_database_initialization(tmp_path: Path):
    """Test that the database initializes correctly with tables and indexes."""
    test_db = tmp_path / "test.db"
    
    # Initialize the database
    initialize_database(test_db)
    
    assert test_db.exists(), "Database file was not created"
    
    # Check tables
    conn = get_connection(test_db)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]
    
    expected_tables = {
        "feedback_raw", "feedback_processed", "sentiment_results",
        "complaints", "suggestions", "topic_requests", "processing_log"
    }
    for t in expected_tables:
        assert t in tables, f"Table {t} missing"

def test_idempotent_initialization(tmp_path: Path):
    """Test that running initialization twice is safe and does not drop data."""
    test_db = tmp_path / "test.db"
    
    initialize_database(test_db)
    
    # Insert a dummy record
    conn = get_connection(test_db)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO processing_log (processing_stage, status) VALUES ('test', 'started')"
    )
    conn.commit()
    
    # Initialize again
    initialize_database(test_db)
    
    # Check if the record is still there
    cursor.execute("SELECT COUNT(*) FROM processing_log")
    count = cursor.fetchone()[0]
    assert count == 1, "Data was lost upon re-initialization"
    conn.close()

def test_foreign_keys_enabled(tmp_path: Path):
    """Test that PRAGMA foreign_keys is ON by default."""
    test_db = tmp_path / "test.db"
    initialize_database(test_db)
    
    conn = get_connection(test_db)
    cursor = conn.cursor()
    
    cursor.execute("PRAGMA foreign_keys")
    fk_enabled = cursor.fetchone()[0]
    assert fk_enabled == 1, "Foreign keys are not enabled"
    conn.close()
