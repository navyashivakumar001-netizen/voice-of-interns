-- database/schema.sql
-- Voice of Interns™ — Enterprise SQLite Schema (v2.0)

-- 1. RAW FEEDBACK TABLE
CREATE TABLE IF NOT EXISTS feedback_raw (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    feedback_id TEXT NOT NULL UNIQUE,
    dataset_id TEXT DEFAULT 'default_ds_v1',
    feedback_hash TEXT,
    source_type TEXT NOT NULL,
    source_reference TEXT,
    source_row_number INTEGER,
    timestamp TEXT,
    intern_name TEXT,
    intern_id TEXT,
    email TEXT,
    college TEXT,
    batch TEXT,
    session_name TEXT,
    trainer_name TEXT,
    session_date TEXT,
    trainer_rating TEXT,
    session_rating TEXT,
    practical_examples_rating TEXT,
    communication_rating TEXT,
    doubt_clarification_rating TEXT,
    overall_satisfaction_rating TEXT,
    session_understandable TEXT,
    attend_same_trainer_again TEXT,
    liked_most TEXT,
    improvement_feedback TEXT,
    suggestions_text TEXT,
    topics_to_learn TEXT,
    department TEXT,
    cgpa REAL,
    internship_domain TEXT,
    completion_status TEXT DEFAULT 'Completed',
    post_internship_requests TEXT,
    ppo_interest INTEGER DEFAULT 0,
    requested_skills TEXT,
    attendance_status TEXT,
    attendance_percentage REAL,
    project_name TEXT,
    mentor_name TEXT,
    dynamic_attributes TEXT,
    processing_status TEXT NOT NULL DEFAULT 'pending',
    validation_status TEXT NOT NULL DEFAULT 'not_validated',
    is_duplicate INTEGER NOT NULL DEFAULT 0,
    imported_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_raw_intern_id ON feedback_raw(intern_id);
CREATE INDEX IF NOT EXISTS idx_raw_batch ON feedback_raw(batch);
CREATE INDEX IF NOT EXISTS idx_raw_trainer_name ON feedback_raw(trainer_name);
CREATE INDEX IF NOT EXISTS idx_raw_session_name ON feedback_raw(session_name);
CREATE INDEX IF NOT EXISTS idx_raw_session_date ON feedback_raw(session_date);
CREATE INDEX IF NOT EXISTS idx_raw_processing_status ON feedback_raw(processing_status);
CREATE INDEX IF NOT EXISTS idx_raw_dataset_id ON feedback_raw(dataset_id);


-- 2. PROCESSED FEEDBACK TABLE
CREATE TABLE IF NOT EXISTS feedback_processed (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    feedback_id TEXT NOT NULL UNIQUE,
    raw_feedback_id INTEGER NOT NULL UNIQUE,
    dataset_id TEXT DEFAULT 'default_ds_v1',
    timestamp TEXT,
    intern_name TEXT,
    intern_id TEXT,
    email TEXT,
    college TEXT,
    batch TEXT,
    session_name TEXT,
    trainer_name TEXT,
    session_date TEXT,
    trainer_rating INTEGER CHECK(trainer_rating IS NULL OR trainer_rating BETWEEN 1 AND 5),
    session_rating INTEGER CHECK(session_rating IS NULL OR session_rating BETWEEN 1 AND 5),
    practical_examples_rating INTEGER CHECK(practical_examples_rating IS NULL OR practical_examples_rating BETWEEN 1 AND 5),
    communication_rating INTEGER CHECK(communication_rating IS NULL OR communication_rating BETWEEN 1 AND 5),
    doubt_clarification_rating INTEGER CHECK(doubt_clarification_rating IS NULL OR doubt_clarification_rating BETWEEN 1 AND 5),
    overall_satisfaction_rating INTEGER CHECK(overall_satisfaction_rating IS NULL OR overall_satisfaction_rating BETWEEN 1 AND 5),
    session_understandable INTEGER CHECK(session_understandable IS NULL OR session_understandable IN (0, 1)),
    attend_same_trainer_again INTEGER CHECK(attend_same_trainer_again IS NULL OR attend_same_trainer_again IN (0, 1)),
    liked_most_clean TEXT,
    improvement_feedback_clean TEXT,
    suggestions_text_clean TEXT,
    topics_to_learn_clean TEXT,
    combined_feedback_clean TEXT,
    department TEXT,
    cgpa REAL,
    internship_domain TEXT,
    completion_status TEXT DEFAULT 'Completed',
    post_internship_requests TEXT,
    ppo_interest INTEGER DEFAULT 0,
    requested_skills TEXT,
    attendance_status TEXT,
    attendance_percentage REAL,
    project_name TEXT,
    mentor_name TEXT,
    dynamic_attributes TEXT,
    processed_at TEXT NOT NULL,
    processing_version TEXT,
    processing_status TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(raw_feedback_id) REFERENCES feedback_raw(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_processed_intern_id ON feedback_processed(intern_id);
CREATE INDEX IF NOT EXISTS idx_processed_batch ON feedback_processed(batch);
CREATE INDEX IF NOT EXISTS idx_processed_trainer_name ON feedback_processed(trainer_name);
CREATE INDEX IF NOT EXISTS idx_processed_session_name ON feedback_processed(session_name);
CREATE INDEX IF NOT EXISTS idx_processed_session_date ON feedback_processed(session_date);
CREATE INDEX IF NOT EXISTS idx_processed_dataset_id ON feedback_processed(dataset_id);


-- 3. DATASETS METADATA TABLE
CREATE TABLE IF NOT EXISTS datasets (
    dataset_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    internship_cycle TEXT,
    reporting_period TEXT,
    questionnaire_version TEXT,
    upload_date TEXT NOT NULL,
    filename TEXT NOT NULL,
    total_records INTEGER DEFAULT 0,
    processing_status TEXT DEFAULT 'processed',
    is_active INTEGER DEFAULT 0,
    is_archived INTEGER DEFAULT 0,
    data_quality_score REAL DEFAULT 100.0,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);


-- 4. DATASET CAPABILITIES TABLE
CREATE TABLE IF NOT EXISTS dataset_capabilities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dataset_id TEXT NOT NULL,
    capability_key TEXT NOT NULL,
    is_available INTEGER DEFAULT 1,
    unlocked_by_columns TEXT,
    fallback_strategy TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(dataset_id) REFERENCES datasets(dataset_id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_capabilities_ds ON dataset_capabilities(dataset_id);


-- 5. COLUMN METADATA TABLE
CREATE TABLE IF NOT EXISTS column_metadata (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dataset_id TEXT NOT NULL,
    raw_header TEXT NOT NULL,
    canonical_name TEXT NOT NULL,
    data_type TEXT NOT NULL,
    category TEXT NOT NULL,
    is_mandatory INTEGER DEFAULT 0,
    is_dynamic INTEGER DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(dataset_id) REFERENCES datasets(dataset_id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_col_meta_ds ON column_metadata(dataset_id);


-- 6. QUESTIONNAIRE VERSIONS TABLE
CREATE TABLE IF NOT EXISTS questionnaire_versions (
    version_id TEXT PRIMARY KEY,
    version_name TEXT NOT NULL,
    dataset_id TEXT,
    total_questions INTEGER DEFAULT 0,
    mandatory_questions INTEGER DEFAULT 0,
    dynamic_questions INTEGER DEFAULT 0,
    header_fingerprint TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);


-- 7. DYNAMIC METRICS TABLE
CREATE TABLE IF NOT EXISTS dynamic_metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dataset_id TEXT NOT NULL,
    metric_key TEXT NOT NULL,
    display_name TEXT NOT NULL,
    metric_type TEXT NOT NULL, -- 'rating', 'text', 'boolean', 'numeric'
    raw_column TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(dataset_id) REFERENCES datasets(dataset_id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_dynamic_metrics_ds ON dynamic_metrics(dataset_id);


-- 8. DATASET HISTORY TABLE
CREATE TABLE IF NOT EXISTS dataset_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dataset_id TEXT NOT NULL,
    action TEXT NOT NULL,
    details TEXT,
    performed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);


-- 9. SENTIMENT RESULTS TABLE
CREATE TABLE IF NOT EXISTS sentiment_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    feedback_id TEXT NOT NULL,
    processed_feedback_id INTEGER NOT NULL,
    text_field TEXT NOT NULL,
    sentiment TEXT NOT NULL CHECK(sentiment IN ('positive', 'neutral', 'negative')),
    sentiment_score REAL,
    confidence_score REAL,
    analysis_method TEXT,
    model_version TEXT,
    analyzer_version TEXT,
    analyzed_at TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(processed_feedback_id) REFERENCES feedback_processed(id) ON DELETE CASCADE,
    UNIQUE(processed_feedback_id, text_field, analysis_method, model_version, analyzer_version)
);

CREATE INDEX IF NOT EXISTS idx_sentiment_val ON sentiment_results(sentiment);
CREATE INDEX IF NOT EXISTS idx_sentiment_processed_id ON sentiment_results(processed_feedback_id);


-- 10. COMPLAINTS TABLE
CREATE TABLE IF NOT EXISTS complaints (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    feedback_id TEXT NOT NULL,
    processed_feedback_id INTEGER NOT NULL,
    complaint_category TEXT NOT NULL,
    evidence_text TEXT,
    matched_pattern TEXT,
    confidence_score REAL,
    detection_method TEXT,
    detector_version TEXT,
    analyzer_version TEXT,
    detected_at TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(processed_feedback_id) REFERENCES feedback_processed(id) ON DELETE CASCADE,
    UNIQUE(processed_feedback_id, complaint_category)
);

CREATE INDEX IF NOT EXISTS idx_complaints_category ON complaints(complaint_category);
CREATE INDEX IF NOT EXISTS idx_complaints_processed_id ON complaints(processed_feedback_id);


-- 11. SUGGESTIONS TABLE
CREATE TABLE IF NOT EXISTS suggestions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    feedback_id TEXT NOT NULL,
    processed_feedback_id INTEGER NOT NULL,
    original_suggestion TEXT,
    normalized_suggestion TEXT NOT NULL,
    evidence_text TEXT,
    confidence_score REAL,
    extraction_method TEXT,
    analyzer_version TEXT,
    extracted_at TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(processed_feedback_id) REFERENCES feedback_processed(id) ON DELETE CASCADE,
    UNIQUE(processed_feedback_id, normalized_suggestion)
);

CREATE INDEX IF NOT EXISTS idx_suggestions_normalized ON suggestions(normalized_suggestion);
CREATE INDEX IF NOT EXISTS idx_suggestions_processed_id ON suggestions(processed_feedback_id);


-- 12. TOPIC REQUESTS TABLE
CREATE TABLE IF NOT EXISTS topic_requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    feedback_id TEXT NOT NULL,
    processed_feedback_id INTEGER NOT NULL,
    original_topic_text TEXT,
    normalized_topic TEXT NOT NULL,
    confidence_score REAL,
    extraction_method TEXT,
    analyzer_version TEXT,
    extracted_at TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(processed_feedback_id) REFERENCES feedback_processed(id) ON DELETE CASCADE,
    UNIQUE(processed_feedback_id, normalized_topic)
);

CREATE INDEX IF NOT EXISTS idx_topics_normalized ON topic_requests(normalized_topic);
CREATE INDEX IF NOT EXISTS idx_topics_processed_id ON topic_requests(processed_feedback_id);


-- 13. PROCESSING LOG TABLE
CREATE TABLE IF NOT EXISTS processing_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    feedback_id TEXT,
    raw_feedback_id INTEGER,
    processing_stage TEXT NOT NULL,
    status TEXT NOT NULL,
    message TEXT,
    error_type TEXT,
    started_at TEXT,
    completed_at TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_processing_log_feedback_id ON processing_log(feedback_id);
CREATE INDEX IF NOT EXISTS idx_processing_log_stage ON processing_log(processing_stage);
CREATE INDEX IF NOT EXISTS idx_processing_log_status ON processing_log(status);
CREATE INDEX IF NOT EXISTS idx_processing_log_created ON processing_log(created_at);
