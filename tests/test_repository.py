"""
Tests for the repository layer logic.
"""
import pytest
import sqlite3
from pathlib import Path
from datetime import datetime

from database.db import initialize_database, get_connection
from database.repository import (
    insert_raw_feedback, get_raw_feedback_by_feedback_id, DuplicateFeedbackError,
    insert_processed_feedback, get_processed_feedback_by_id,
    insert_sentiment_result, get_sentiment_results_for_feedback,
    insert_complaint, get_complaints_for_feedback,
    insert_suggestion, get_suggestions_for_feedback,
    insert_topic_request, get_topics_for_feedback,
    insert_processing_log, get_processing_logs_for_feedback,
    get_table_counts
)

@pytest.fixture
def db_path(tmp_path: Path):
    """Fixture to provide an initialized temporary database."""
    test_db = tmp_path / "test.db"
    initialize_database(test_db)
    return test_db

def test_insert_raw_feedback_and_get(db_path: Path):
    """Test raw feedback insertion, including preserving invalid rating strings."""
    record = {
        "feedback_id": "RAW-001",
        "source_type": "csv",
        "trainer_rating": "6",  # Invalid text explicitly preserved
        "imported_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat(),
        "is_duplicate": 0
    }
    
    raw_id = insert_raw_feedback(record, db_path)
    assert raw_id > 0
    
    fetched = get_raw_feedback_by_feedback_id("RAW-001", db_path)
    assert fetched is not None
    assert fetched["trainer_rating"] == "6"

def test_duplicate_raw_feedback(db_path: Path):
    """Test that duplicate feedback IDs are rejected with a specific exception."""
    record = {
        "feedback_id": "DUP-001",
        "source_type": "csv",
        "imported_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat()
    }
    
    insert_raw_feedback(record, db_path)
    
    with pytest.raises(DuplicateFeedbackError):
        insert_raw_feedback(record, db_path)

def test_processed_feedback_rating_constraint(db_path: Path):
    """Test that processed feedback rejects invalid rating values."""
    raw_record = {
        "feedback_id": "RAW-002",
        "source_type": "csv",
        "imported_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat()
    }
    raw_id = insert_raw_feedback(raw_record, db_path)
    
    proc_record = {
        "feedback_id": "RAW-002",
        "raw_feedback_id": raw_id,
        "trainer_rating": 6,  # Should violate CHECK constraint
        "processed_at": datetime.utcnow().isoformat(),
        "processing_version": "1.0",
        "processing_status": "completed"
    }
    
    with pytest.raises(sqlite3.IntegrityError, match="CHECK constraint failed"):
        insert_processed_feedback(proc_record, db_path)

def test_multiple_complaints_and_topics(db_path: Path):
    """Test that multiple complaints and topics can exist for one processed feedback."""
    raw_id = insert_raw_feedback({
        "feedback_id": "RAW-003", "source_type": "csv",
        "imported_at": datetime.utcnow().isoformat(), "updated_at": datetime.utcnow().isoformat()
    }, db_path)
    
    proc_id = insert_processed_feedback({
        "feedback_id": "RAW-003", "raw_feedback_id": raw_id,
        "processed_at": datetime.utcnow().isoformat(),
        "processing_version": "1.0", "processing_status": "completed"
    }, db_path)
    
    # Insert multiple complaints
    insert_complaint({"feedback_id": "RAW-003", "processed_feedback_id": proc_id, "complaint_category": "Fast Teaching", "detected_at": datetime.utcnow().isoformat()}, db_path)
    insert_complaint({"feedback_id": "RAW-003", "processed_feedback_id": proc_id, "complaint_category": "Poor Audio", "detected_at": datetime.utcnow().isoformat()}, db_path)
    
    complaints = get_complaints_for_feedback(proc_id, db_path)
    assert len(complaints) == 2
    
    # Insert multiple topics
    insert_topic_request({"feedback_id": "RAW-003", "processed_feedback_id": proc_id, "normalized_topic": "Machine Learning", "extracted_at": datetime.utcnow().isoformat()}, db_path)
    insert_topic_request({"feedback_id": "RAW-003", "processed_feedback_id": proc_id, "normalized_topic": "SQL", "extracted_at": datetime.utcnow().isoformat()}, db_path)
    
    topics = get_topics_for_feedback(proc_id, db_path)
    assert len(topics) == 2

def test_duplicate_complaint_ignored(db_path: Path):
    """Test that exact duplicate complaints for the same feedback are gracefully ignored."""
    raw_id = insert_raw_feedback({"feedback_id": "RAW-004", "source_type": "csv", "imported_at": "", "updated_at": ""}, db_path)
    proc_id = insert_processed_feedback({"feedback_id": "RAW-004", "raw_feedback_id": raw_id, "processed_at": "", "processing_status": "completed"}, db_path)
    
    complaint = {
        "feedback_id": "RAW-004", "processed_feedback_id": proc_id,
        "complaint_category": "Internet Issue", "detected_at": ""
    }
    
    res1 = insert_complaint(complaint, db_path)
    assert res1 > 0
    
    res2 = insert_complaint(complaint, db_path)
    assert res2 == -1  # Expect ignored
    
    assert len(get_complaints_for_feedback(proc_id, db_path)) == 1

def test_cascade_deletion(db_path: Path):
    """Test ON DELETE CASCADE behavior."""
    raw_id = insert_raw_feedback({"feedback_id": "RAW-005", "source_type": "csv", "imported_at": "", "updated_at": ""}, db_path)
    proc_id = insert_processed_feedback({"feedback_id": "RAW-005", "raw_feedback_id": raw_id, "processed_at": "", "processing_status": "completed"}, db_path)
    insert_complaint({"feedback_id": "RAW-005", "processed_feedback_id": proc_id, "complaint_category": "Fast Teaching", "detected_at": ""}, db_path)
    
    # Manually delete raw feedback
    with get_connection(db_path) as conn:
        conn.execute("DELETE FROM feedback_raw WHERE id = ?", (raw_id,))
        conn.commit()
    
    # Ensure processed and complaints are deleted
    assert get_processed_feedback_by_id(proc_id, db_path) is None
    assert len(get_complaints_for_feedback(proc_id, db_path)) == 0

def test_processing_logs(db_path: Path):
    """Test that processing logs can be inserted and retrieved."""
    insert_processing_log({
        "feedback_id": "LOG-001", "processing_stage": "ingestion", "status": "completed"
    }, db_path)
    
    logs = get_processing_logs_for_feedback("LOG-001", db_path)
    assert len(logs) == 1
    assert logs[0]["processing_stage"] == "ingestion"

def test_get_table_counts(db_path: Path):
    """Test retrieving table counts utility."""
    raw_id = insert_raw_feedback({"feedback_id": "COUNT-001", "source_type": "csv", "imported_at": "", "updated_at": ""}, db_path)
    counts = get_table_counts(db_path)
    assert counts["feedback_raw"] == 1
    assert counts["feedback_processed"] == 0
