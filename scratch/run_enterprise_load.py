import sys, pathlib
sys.path.append('d:/White and Box Internship/voice-of-interns')
from ingestion.csv_loader import load_csv

file_path = pathlib.Path('d:/White and Box Internship/voice-of-interns/data/raw/voice_of_interns_enterprise_dataset_v1.csv')
inserted, skipped, errors = load_csv(file_path)
print('Enterprise Result', inserted, skipped, errors)
