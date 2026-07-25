"""
Test script to execute all page render functions in app.py directly.
"""
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

import streamlit as st
import app

def test_all_pages():
    print("Testing rendering of all application pages...")
    pages = [
        ("Home", app.render_home),
        ("Executive Overview", app.render_executive_overview),
        ("Trainer Analytics", app.render_trainer_analytics),
        ("Session Analytics", app.render_session_analytics),
        ("Batch Analytics", app.render_batch_analytics),
        ("Feedback Intelligence", app.render_feedback_intelligence),
        ("Feedback Explorer", app.render_feedback_explorer),
        ("Reports", app.render_reports),
        ("Settings", app.render_settings),
    ]
    
    for name, render_fn in pages:
        print(f"Testing page: {name}...")
        try:
            render_fn()
            print(f"  ✅ {name} rendered without exception.")
        except Exception as e:
            print(f"  ❌ {name} failed with error: {e}")
            raise e

    print("ALL PAGE RENDER FUNCTIONS TESTED SUCCESSFULLY WITH ZERO EXCEPTIONS!")

if __name__ == "__main__":
    test_all_pages()
