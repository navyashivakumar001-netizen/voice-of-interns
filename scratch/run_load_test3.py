import sys, traceback
from pathlib import Path

# Add project root to sys.path
project_root = Path(__file__).resolve().parents[2]
sys.path.append(str(project_root))

from ingestion.csv_loader import load_csv

csv_path = project_root / 'data' / 'raw' / 'sample_feedback.csv'
try:
    inserted, skipped, errors = load_csv(csv_path)
    print('Result: inserted={}, skipped={}, errors={}'.format(inserted, skipped, errors))
except Exception as e:
    print('Exception:', e)
    traceback.print_exc()
