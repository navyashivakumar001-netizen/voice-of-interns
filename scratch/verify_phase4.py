import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from database.db import initialize_database
from ingestion.csv_loader import load_csv
from config.settings import DB_PATH, RAW_DATA_DIR

def verify():
    # Use the real database path or a temporary one
    # We will use the real database as it's Phase 4 actual ingestion
    db_path = DB_PATH
    initialize_database(db_path)
    
    csv_path = RAW_DATA_DIR / "sample_feedback.csv"
    
    inserted, skipped, errors = load_csv(csv_path, db_path)
    
    print(f"Verification Results:")
    print(f"Inserted: {inserted} (Expected: 180)")
    print(f"Skipped: {skipped} (Expected: 3)")
    print(f"Errors: {errors} (Expected: 0)")
    
    from ingestion.validator import run_validation
    valid, invalid = run_validation(db_path=db_path)
    print(f"Validation Valid: {valid}")
    print(f"Validation Invalid: {invalid}")

if __name__ == "__main__":
    verify()
