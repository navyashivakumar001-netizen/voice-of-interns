import pathlib, sys
sys.path.append('d:/White and Box Internship/voice-of-interns')
from ingestion.csv_loader import load_csv

sample_path = pathlib.Path('d:/White and Box Internship/voice-of-interns/data/raw/sample_feedback.csv')
enterprise_path = pathlib.Path('d:/White and Box Internship/voice-of-interns/data/raw/voice_of_interns_enterprise_dataset_v1.csv')

print('Loading sample dataset...')
ins_s, skip_s, err_s = load_csv(sample_path)
print('Sample result', ins_s, skip_s, err_s)

print('Loading enterprise dataset...')
ins_e, skip_e, err_e = load_csv(enterprise_path)
print('Enterprise result', ins_e, skip_e, err_e)
