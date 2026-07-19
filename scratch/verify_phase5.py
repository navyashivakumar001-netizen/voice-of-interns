import sys
from pathlib import Path
import sqlite3

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from database.db import initialize_database, get_connection
from cleaning.cleaner import run_cleaning
from config.settings import DB_PATH

def verify():
    db_path = DB_PATH
    
    cleaned, errors = run_cleaning(db_path=db_path)
    
    print(f"Verification Results:")
    print(f"Cleaned: {cleaned} (Expected: 177)")
    print(f"Errors: {errors} (Expected: 0)")
    
    with get_connection(db_path) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM feedback_processed")
        total = cursor.fetchone()[0]
        print(f"Total processed in DB: {total}")
    
if __name__ == "__main__":
    verify()
