"""
Verification Test Suite V2 for Voice of Interns™
Validates Enterprise Dataset Manager, Multi-Dataset Filtering, Comparison Mode,
and Enterprise Theme NLP Engine.
"""

import sys
import io
from pathlib import Path
import pandas as pd

# Force UTF-8 output encoding for console
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from database.db import initialize_database, get_connection
from database.repository import get_all_datasets
from services.dynamic_engine import (
    get_active_dataset_ids,
    set_active_dataset_ids,
    filter_df_by_dataset,
    is_comparative_mode,
    parse_dynamic_json_attributes,
    detect_column_types
)
from services.nlp_engine import (
    preprocess_text,
    extract_phrases_and_keywords,
    classify_text_to_themes,
    extract_top_themes,
    extract_top_keyphrases,
    get_theme_matrix_by_dimension,
    generate_executive_nlp_insights,
    STOPWORDS
)

def run_v2_verification():
    print("=========================================================")
    print("STARTING V2 ENTERPRISE PLATFORM VERIFICATION")
    print("=========================================================")

    # 1. Initialize Database
    print("\n1. Initializing Database...")
    initialize_database()
    
    # 2. Test Dataset Manager & Dynamic SQLite Querying
    print("\n2. Testing Dynamic Dataset Manager & Metadata Cards...")
    datasets = [dict(d) for d in get_all_datasets()]
    print(f"  Total Uploaded Datasets in SQLite: {len(datasets)}")
    assert len(datasets) > 0, "Expected registered datasets in SQLite database!"
    for d in datasets:
        print(f"  - [{d['dataset_id']}] {d['name']} | Period: {d.get('reporting_period')} | Records: {d.get('total_records')} | DQS: {d.get('data_quality_score')}%")

    # 3. Test Multi-Dataset Selection & Filtering
    print("\n3. Testing Multiselect Dataset Context & Filtering...")
    selected_ids = [datasets[0]['dataset_id']]
    if len(datasets) > 1:
        selected_ids.append(datasets[1]['dataset_id'])
        
    set_active_dataset_ids(selected_ids)
    print(f"  Active Selected IDs: {get_active_dataset_ids()}")
    
    with get_connection() as conn:
        df = pd.read_sql_query("SELECT * FROM feedback_processed", conn)
    df = parse_dynamic_json_attributes(df)
    
    filtered_df = filter_df_by_dataset(df)
    print(f"  Filtered Rows for Selected IDs {selected_ids}: {len(filtered_df)} of {len(df)}")
    assert len(filtered_df) <= len(df), "Filtered dataframe size mismatch!"

    # 4. Test Enterprise Theme NLP Engine Preprocessing & Stopword Filter
    print("\n4. Testing NLP Preprocessing & Enterprise Stopword Removal...")
    sample_text = "Please would provide additional sessions on hands-on practical lab coding and project guidance. Really need more practice!"
    cleaned = preprocess_text(sample_text)
    extracted_phrases = extract_phrases_and_keywords(sample_text)
    
    print(f"  Raw Input: '{sample_text}'")
    print(f"  Cleaned Text: '{cleaned}'")
    print(f"  Extracted Phrases/Keyphrases: {extracted_phrases}")
    
    # Check that forbidden generic words are 100% removed
    forbidden = {"please", "would", "provide", "additional", "session", "sessions", "really", "need", "more"}
    found_forbidden = [w for w in extracted_phrases if w in forbidden]
    print(f"  Forbidden Words Found: {found_forbidden}")
    assert len(found_forbidden) == 0, f"Meaningless words leaked through NLP filter: {found_forbidden}"

    # 5. Test Business Theme Classification & Synonym Mapping
    print("\n5. Testing Business Theme Classification & Synonym Mapping...")
    themes = classify_text_to_themes(sample_text)
    print(f"  Classified Business Themes: {themes}")
    assert any("Hands-on" in t for t in themes), "Failed to classify Hands-on Learning theme!"
    assert any("Project Guidance" in t for t in themes), "Failed to classify Project Guidance theme!"

    # 6. Test NLP Aggregation & Cross-Dimension Theme Matrices
    print("\n6. Testing NLP Aggregations & Cross-Dimension Breakdowns...")
    top_themes_df = extract_top_themes(df.get("improvement_feedback_clean", df.get("improvement_feedback", pd.Series())), top_n=5)
    print("  Top Business Themes Extracted:")
    print(top_themes_df.to_string(index=False))

    top_phrases_df = extract_top_keyphrases(df.get("topics_to_learn_clean", df.get("topics_to_learn", pd.Series())), top_n=5)
    print("\n  Top Keyphrases Extracted:")
    print(top_phrases_df.to_string(index=False))

    matrix_dept = get_theme_matrix_by_dimension(df, "department", "combined_feedback_clean")
    print(f"\n  Department Theme Matrix Shape: {matrix_dept.shape}")

    matrix_period = get_theme_matrix_by_dimension(df, "dataset_id", "combined_feedback_clean")
    print(f"  Reporting Period Theme Matrix Shape: {matrix_period.shape}")

    # 7. Test AI Executive Insights Generator
    print("\n7. Testing AI Executive Summary Insights Generator...")
    insights = generate_executive_nlp_insights(df)
    for insight in insights:
        print(f"  {insight}")

    # 8. Foreign Key Audit
    print("\n8. Auditing SQL Foreign Keys & Database Integrity...")
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("PRAGMA foreign_key_check;")
        fk = cur.fetchall()
        assert len(fk) == 0, f"Foreign Key violations found: {fk}"
        print(f"  Foreign Key Violations: {len(fk)}")

    print("\n=========================================================")
    print("ALL V2 ENTERPRISE VERIFICATION TESTS PASSED SUCCESSFULLY")
    print("=========================================================")

if __name__ == "__main__":
    run_v2_verification()
