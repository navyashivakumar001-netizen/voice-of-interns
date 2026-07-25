"""
CLI Utility to perform a complete database reset.
Clears all dataset records, feedback records, metadata, metrics, and history,
preserving table schemas.
"""
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from database.repository import reset_database, get_table_counts

def main():
    print("Resetting database...")
    counts = reset_database()
    print("Database reset completed successfully.")
    print("Table Verification:")
    for table, count in counts.items():
        print(f"  - {table}: {count} rows")
        
    print("\nSummary Verification:")
    print(f"  Datasets table = {counts.get('datasets', 0)} rows")
    print(f"  Feedback (raw) table = {counts.get('feedback_raw', 0)} rows")
    print(f"  Feedback (processed) table = {counts.get('feedback_processed', 0)} rows")
    print(f"  Metadata tables = {counts.get('column_metadata', 0)} rows")
    print(f"  Dynamic metrics = {counts.get('dynamic_metrics', 0)} rows")
    print(f"  Questionnaire versions = {counts.get('questionnaire_versions', 0)} rows")

if __name__ == "__main__":
    main()
