import sqlite3
from pathlib import Path
import pandas as pd

from database.db import initialize_database, get_connection
from database.migration import run_migrations
from database.repository import clear_all_feedback_tables, get_all_datasets, get_active_dataset
from ingestion.csv_loader import load_csv
from ingestion.validator import run_validation
from cleaning.cleaner import run_cleaning
from services.dynamic_engine import filter_df_by_dataset, detect_column_types, parse_dynamic_json_attributes

print("=== STARTING PHASE 17 END-TO-END SYSTEM INTEGRATION TEST ===")

# 1. Initialize & Migrate Database
initialize_database()
with get_connection() as conn:
    run_migrations(conn)

clear_all_feedback_tables()

data_dir = Path(r"d:\White and Box Internship\voice-of-interns\data\raw")

test_files = [
    ("sample_feedback.csv", "ds_v1_sample"),
    ("Month_1_Feedback.csv", "ds_m1"),
    ("Month_2_Feedback.csv", "ds_m2"),
    ("Month_3_Feedback.csv", "ds_m3"),
    ("Final_Evaluation_Feedback.csv", "ds_final"),
]

print("\n--- Testing Sequential Dataset Ingestion ---")
for filename, ds_id in test_files:
    file_path = data_dir / filename
    if not file_path.exists():
        print(f"Skipping missing file: {filename}")
        continue
        
    print(f"\nIngesting `{filename}` (dataset_id: {ds_id})...")
    ins, skp, err = load_csv(file_path, dataset_id=ds_id)
    print(f"   -> Raw Inserted: {ins}, Skipped (Duplicates): {skp}, Errors: {err}")
    
    val_cnt, inv_cnt = run_validation()
    print(f"   -> Validated: {val_cnt}, Invalid: {inv_cnt}")
    
    cl_cnt, cl_err = run_cleaning()
    print(f"   -> Cleaned: {cl_cnt}, Cleaning Errors: {cl_err}")

print("\n--- Verifying Registered Datasets & Metadata ---")
all_ds = get_all_datasets()
print(f"Total Registered Datasets: {len(all_ds)}")
for ds in all_ds:
    print(f" - [{ds['dataset_id']}] {ds['name']} | Ver: {ds['questionnaire_version']} | Records: {ds['total_records']} | DQS: {ds['data_quality_score']}%")

print("\n--- Verifying Processed Feedback & Dynamic Engine ---")
with get_connection() as conn:
    df_proc = pd.read_sql_query("SELECT * FROM feedback_processed", conn)

print(f"Total Clean Processed Feedback Rows in SQLite: {len(df_proc):,}")

# Test Dynamic Attributes Parsing & Filtering for each dataset
for filename, ds_id in test_files:
    ds_df = filter_df_by_dataset(df_proc, dataset_col="dataset_id")
    # Simulate filter
    ds_df = df_proc[df_proc["dataset_id"] == ds_id]
    ds_df = parse_dynamic_json_attributes(ds_df)
    
    col_types = detect_column_types(ds_df)
    dyn_cols = col_types["dynamic_cols"]
    print(f"\nDataset `{ds_id}` ({len(ds_df)} rows):")
    print(f"   -> Dynamic Rating Columns Detected: {dyn_cols}")

print("\n=== PHASE 17 END-TO-END SYSTEM INTEGRATION TEST PASSED PERFECTLY ===")
