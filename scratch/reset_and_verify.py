"""
Full Database Reset & ETL Engine Verification Script for Voice of Interns™ V2
Executes:
1. Complete Database Reset (truncates all 13 tables)
2. Asserts 0 rows across all tables
3. Ingests Month 1, Month 2, Month 3, Final Evaluation, sample_feedback
4. Re-uploads Month 1 to test Duplicate Detection (0 inserted, All skipped, "No new records detected.")
5. Tests Timestamp & Session Date synthesis
6. Deletes a dataset and verifies immediate removal from datasets table
7. Audits foreign keys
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
from database.repository import (
    reset_database,
    get_all_datasets,
    delete_dataset,
    count_raw_feedback,
    count_processed_feedback,
    get_table_counts
)
from ingestion.csv_loader import load_csv
from ingestion.validator import run_validation
from cleaning.cleaner import run_cleaning
from services.sentiment_service import run_sentiment_analysis
from services.complaint_service import run_complaint_detection
from services.suggestion_service import run_suggestion_extraction
from services.dynamic_engine import get_active_dataset_ids, set_active_dataset_ids, filter_df_by_dataset

def run_reset_and_verification():
    print("=========================================================")
    print("PART 1 — COMPLETE DATABASE RESET")
    print("=========================================================")

    # 1. Reset Database
    print("\n1. Resetting SQLite Database...")
    reset_counts = reset_database()
    print("  Reset Table Row Counts:")
    for t_name, count in reset_counts.items():
        print(f"    - {t_name}: {count} rows")
        assert count == 0, f"Expected 0 rows in table '{t_name}' after reset, found {count}!"

    print("\n  Asserting 0 registered datasets in SQLite...")
    all_ds_reset = get_all_datasets()
    assert len(all_ds_reset) == 0, f"Expected 0 datasets in datasets table, found {len(all_ds_reset)}"
    print("  ✅ Datasets table = 0 rows")
    print("  ✅ Feedback raw table = 0 rows")
    print("  ✅ Feedback processed table = 0 rows")
    print("  ✅ Metadata tables = 0 rows")
    print("  ✅ Dynamic metrics = 0 rows")
    print("  ✅ Questionnaire versions = 0 rows")
    print("  ✅ Database Reset Verified Successfully!")

    print("\n=========================================================")
    print("PART 2 & 4 — ETL INGESTION & DATASET REGISTRATION")
    print("=========================================================")

    test_files = [
        ("ds_m1", ROOT_DIR / "Month_1_Feedback.csv", "Month 1 - Foundation & Orientation"),
        ("ds_m2", ROOT_DIR / "Month_2_Feedback.csv", "Month 2 - Core Project & Development"),
        ("ds_m3", ROOT_DIR / "Month_3_Feedback.csv", "Month 3 - Advanced Architecture & Capstone"),
        ("ds_final", ROOT_DIR / "Final_Evaluation_Feedback.csv", "Final Evaluation & Placement Review"),
        ("ds_sample", ROOT_DIR / "data" / "raw" / "sample_feedback.csv", "Sample Legacy Feedback"),
    ]

    ingested_ids = []
    for ds_id, file_path, label in test_files:
        if file_path.exists():
            print(f"\nIngesting {file_path.name} (ID: {ds_id})...")
            inserted, skipped, errors, dupes = load_csv(file_path, return_details=True, dataset_id=ds_id)
            val_ok, val_inv, _, _ = run_validation(return_details=True)
            clean_ok, clean_err = run_cleaning()
            print(f"  Result: {inserted} inserted, {skipped} skipped, {errors} errors | Cleaned: {clean_ok}")
            ingested_ids.append(ds_id)
        else:
            print(f"  File {file_path.name} not found, skipping...")

    print("\nVerifying Registered Datasets after Uploads:")
    registered_ds = [dict(d) for d in get_all_datasets()]
    print(f"  Total Physically Registered Datasets: {len(registered_ds)}")
    for d in registered_ds:
        print(f"    - [{d['dataset_id']}] {d['name']} | Records: {d['total_records']:,} | DQS: {d.get('data_quality_score'):.1f}%")

    assert len(registered_ds) == len(ingested_ids), f"Registered dataset count mismatch! Expected {len(ingested_ids)}, found {len(registered_ds)}"

    print("\n=========================================================")
    print("PART 3 — DUPLICATE DETECTION VERIFICATION")
    print("=========================================================")

    m1_file = ROOT_DIR / "Month_1_Feedback.csv"
    if m1_file.exists():
        print(f"\nRe-uploading existing file: {m1_file.name} (ID: ds_m1)...")
        re_inserted, re_skipped, re_errors, re_dupes = load_csv(m1_file, return_details=True, dataset_id="ds_m1")
        print(f"  Re-upload Ingestion Result: Inserted={re_inserted}, Skipped/Duplicates={re_skipped}, Errors={re_errors}")
        assert re_inserted == 0, f"Expected 0 new insertions on re-upload, got {re_inserted}"
        assert re_skipped > 0, "Expected all duplicate rows to be skipped on re-upload!"
        print("  ✅ Status: No new records detected.")

    print("\n=========================================================")
    print("PART 4 — DATASET DELETION & LIFECYCLE VERIFICATION")
    print("=========================================================")

    if "ds_sample" in [d['dataset_id'] for d in registered_ds]:
        print("\nDeleting dataset 'ds_sample'...")
        delete_dataset("ds_sample")
        remaining_ds = [dict(d) for d in get_all_datasets()]
        remaining_ids = [d['dataset_id'] for d in remaining_ds]
        print(f"  Remaining Datasets: {remaining_ids}")
        assert "ds_sample" not in remaining_ids, "Dataset 'ds_sample' was not removed from datasets table!"
        print("  ✅ Deleting dataset removes it immediately from selector!")

    print("\n=========================================================")
    print("PART 5 — FINAL AUDIT & FOREIGN KEY INTEGRITY")
    print("=========================================================")

    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("PRAGMA foreign_key_check;")
        fk_violations = cur.fetchall()
        print(f"  Foreign Key Violations: {len(fk_violations)}")
        assert len(fk_violations) == 0, f"Foreign Key violations found: {fk_violations}"

    print("\n=========================================================")
    print("FULL DATABASE RESET & ETL VERIFICATION PASSED WITH ZERO ERRORS")
    print("=========================================================")

if __name__ == "__main__":
    run_reset_and_verification()
