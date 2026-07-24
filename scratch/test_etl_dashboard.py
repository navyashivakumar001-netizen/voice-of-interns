import sys, pathlib
sys.path.append('d:/White and Box Internship/voice-of-interns')

from database.repository import clear_all_feedback_tables, count_raw_feedback, count_processed_feedback
from ingestion.csv_loader import load_csv
from ingestion.validator import run_validation
from cleaning.cleaner import run_cleaning

# 1. Clear database first
print("Clearing database...")
clear_all_feedback_tables()
print("Raw count after clear:", count_raw_feedback())

# 2. Test sample_feedback.csv
sample_path = pathlib.Path('d:/White and Box Internship/voice-of-interns/data/raw/sample_feedback.csv')
print("\n--- Testing Sample CSV ---")
ins_s, skip_s, err_s, dup_s = load_csv(sample_path, return_details=True)
val_ok_s, val_err_s, inv_recs_s, fail_reasons_s = run_validation(return_details=True)
clean_ok_s, clean_err_s = run_cleaning()

print(f"Sample Ingest: Inserted={ins_s}, Skipped={skip_s}, LoadErrors={err_s}")
print(f"Sample Validation: Valid={val_ok_s}, Invalid={val_err_s}")
print(f"Sample Cleaning: Cleaned={clean_ok_s}, CleanErrors={clean_err_s}")
print(f"Raw DB Total={count_raw_feedback()}, Processed DB Total={count_processed_feedback()}")

# 3. Test voice_of_interns_enterprise_dataset_v1.csv
enterprise_path = pathlib.Path('d:/White and Box Internship/voice-of-interns/data/raw/voice_of_interns_enterprise_dataset_v1.csv')
print("\n--- Testing Enterprise CSV ---")
ins_e, skip_e, err_e, dup_e = load_csv(enterprise_path, return_details=True)
val_ok_e, val_err_e, inv_recs_e, fail_reasons_e = run_validation(return_details=True)
clean_ok_e, clean_err_e = run_cleaning()

print(f"Enterprise Ingest: Inserted={ins_e}, Skipped={skip_e}, LoadErrors={err_e}")
print(f"Enterprise Validation: Valid={val_ok_e}, Invalid={val_err_e}")
print(f"Enterprise Cleaning: Cleaned={clean_ok_e}, CleanErrors={clean_err_e}")
print(f"Raw DB Total={count_raw_feedback()}, Processed DB Total={count_processed_feedback()}")

# 4. Test Re-uploading Enterprise CSV (Idempotency / Duplicates)
print("\n--- Testing Re-uploading Enterprise CSV ---")
ins_re, skip_re, err_re, dup_re = load_csv(enterprise_path, return_details=True)
print(f"Re-upload Ingest: Inserted={ins_re}, Skipped={skip_re}, LoadErrors={err_re}")
print(f"Raw DB Total={count_raw_feedback()}, Processed DB Total={count_processed_feedback()}")
