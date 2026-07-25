import sqlite3
from pathlib import Path
from database.db import initialize_database, get_connection
from database.migration import run_migrations
from database.repository import clear_all_feedback_tables
from ingestion.csv_loader import load_csv
from ingestion.validator import run_validation
from cleaning.cleaner import run_cleaning

initialize_database()

with get_connection() as conn:
    run_migrations(conn)

clear_all_feedback_tables()

data_dir = Path(r"d:\White and Box Internship\voice-of-interns\data\raw")
files = [
    ("Month_1_Feedback.csv", "ds_m1"),
    ("Month_2_Feedback.csv", "ds_m2"),
    ("Month_3_Feedback.csv", "ds_m3"),
    ("Final_Evaluation_Feedback.csv", "ds_final"),
]

for filename, ds_id in files:
    file_path = data_dir / filename
    print(f"\n--- Loading {filename} (dataset_id: {ds_id}) ---")
    inserted, skipped, errors = load_csv(file_path, dataset_id=ds_id)
    print(f"Ingested: {inserted}, Skipped: {skipped}, Errors: {errors}")
    val_cnt, inv_cnt = run_validation()
    print(f"Validated: {val_cnt}, Invalid: {inv_cnt}")
    cl_cnt, cl_err = run_cleaning()
    print(f"Cleaned: {cl_cnt}, Clean Errors: {cl_err}")

with get_connection() as conn:
    cursor = conn.cursor()
    cursor.execute("SELECT dataset_id, name, questionnaire_version, total_records, data_quality_score FROM datasets ORDER BY created_at ASC")
    ds_rows = cursor.fetchall()
    print("\nRegistered Datasets in Database:")
    for row in ds_rows:
        print(dict(row))

    cursor.execute("SELECT dataset_id, count(id) as dynamic_count FROM dynamic_metrics GROUP BY dataset_id")
    dyn_rows = cursor.fetchall()
    print("\nDynamic Metrics Count per Dataset:")
    for row in dyn_rows:
        print(dict(row))

print("\nPhase 2 ETL Test Completed Successfully!")
