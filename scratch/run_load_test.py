import traceback
from pathlib import Path
from ingestion.csv_loader import load_csv

csv_path = Path(r'd:/White and Box Internship/voice-of-interns/data/raw/sample_feedback.csv')
try:
    inserted, skipped, errors = load_csv(csv_path)
    print('Result:', inserted, skipped, errors)
except Exception as e:
    print('Exception:', e)
    traceback.print_exc()
