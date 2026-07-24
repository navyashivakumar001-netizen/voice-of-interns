import sys, pathlib
sys.path.append('d:/White and Box Internship/voice-of-interns')

import app

print("Testing app imports and helper functions...")

info = app.get_database_info()
print("Database info:", info)

print("Rendering pages in test mode...")
app.render_executive_overview()
app.render_trainer_analytics()
app.render_session_analytics()
app.render_batch_analytics()
app.render_feedback_intelligence()
app.render_feedback_explorer()
app.render_home()
app.render_reports()
app.render_settings()

print("All app pages rendered successfully!")
