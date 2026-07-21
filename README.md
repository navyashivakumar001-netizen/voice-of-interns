# 🎓 Voice of Interns™

**Enterprise Training Feedback & Learning Analytics Platform**

Voice of Interns™ is a production-ready Streamlit application that ingests intern training feedback from CSV files, processes it through a multi-stage pipeline (validation → cleaning → sentiment analysis → complaint detection → suggestion extraction → topic extraction), stores results in SQLite, and presents interactive analytics dashboards with Plotly visualizations.

---

## ✨ Features

- **📥 CSV Upload & Processing** — Drag-and-drop CSV upload with a full ingestion pipeline
- **✅ Data Validation** — Column mapping, type checking, and constraint enforcement
- **🧹 Data Cleaning** — Text normalization, deduplication, and standardization
- **🎯 Sentiment Analysis** — Rule-based sentiment classification (positive/neutral/negative)
- **⚠️ Complaint Detection** — Keyword-driven complaint categorization (10 categories)
- **💡 Suggestion Extraction** — Automated suggestion normalization (9 categories)
- **📚 Topic Discovery** — Alias-based topic matching (40+ technology topics)
- **📊 Interactive Dashboards** — 7 dashboard pages with live Plotly charts
- **📥 Data Export** — CSV and Excel export of filtered results
- **🔍 Feedback Explorer** — Full-text search, multi-dimensional filtering, sortable tables

---

## 📊 Dashboard Pages

| Page | Description |
|------|-------------|
| 📥 Upload Data | CSV upload with full processing pipeline and progress tracking |
| 🏠 Executive Overview | KPI cards, sentiment pie chart, rating histogram |
| 👨‍🏫 Trainer Analytics | Trainer comparison bar chart, sentiment by trainer |
| 📋 Session Analytics | Session trend line chart, session comparison |
| 📦 Batch Analytics | Batch comparison bar chart, sentiment by batch |
| 🧠 Feedback Intelligence | Sentiment distribution, complaint/suggestion/topic frequency |
| 🔍 Feedback Explorer | Searchable records with filters, CSV/Excel export |

---

## 📁 Folder Structure

```
voice-of-interns/
├── app.py                          # Main Streamlit entry point
├── requirements.txt                # Python dependencies
├── README.md                       # This file
│
├── config/
│   ├── __init__.py
│   ├── settings.py                 # App configuration & constants
│   └── categories.py              # Complaint/suggestion/topic taxonomies
│
├── database/
│   ├── __init__.py
│   ├── db.py                      # SQLite connection & initialization
│   ├── schema.sql                 # Database schema (7 tables)
│   └── repository.py             # CRUD operations for all tables
│
├── ingestion/
│   ├── __init__.py
│   ├── csv_loader.py              # CSV parsing & raw data insertion
│   └── validator.py              # Data validation engine
│
├── cleaning/
│   ├── __init__.py
│   └── cleaner.py                # Text cleaning & normalization
│
├── analytics/
│   ├── __init__.py
│   └── sentiment_analyzer.py     # Rule-based sentiment engine
│
├── services/
│   ├── __init__.py
│   ├── sentiment_service.py      # VADER sentiment service (alternative)
│   ├── complaint_service.py      # Complaint detection service
│   ├── suggestion_service.py     # Suggestion extraction service
│   └── topic_service.py          # Topic extraction service
│
├── dashboard/
│   ├── __init__.py
│   ├── executive_overview.py     # Executive Overview page
│   ├── trainer_analytics.py      # Trainer Analytics page
│   ├── session_analytics.py      # Session Analytics page
│   ├── batch_analytics.py        # Batch Analytics page
│   ├── feedback_intelligence.py  # Feedback Intelligence page
│   └── feedback_explorer.py      # Feedback Explorer page
│
├── reports/
│   ├── __init__.py
│   └── exports/                  # Generated export files
│
├── data/
│   ├── raw/                      # Uploaded CSV files (temporary)
│   └── processed/                # Processed data artifacts
│
├── tests/
│   ├── __init__.py
│   ├── test_ingestion.py
│   ├── test_cleaning.py
│   ├── test_database.py
│   ├── test_repository.py
│   └── test_sentiment.py
│
└── logs/                         # Application log files
```

---

## 🚀 Installation

### Prerequisites

- Python 3.10 or higher
- pip package manager

### Steps

```bash
# 1. Clone the repository
git clone <repository-url>
cd voice-of-interns

# 2. Create a virtual environment (recommended)
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Download NLTK data (for VADER sentiment, if using)
python -c "import nltk; nltk.download('vader_lexicon', quiet=True)"

# 5. Launch the application
streamlit run app.py
```

The application will be available at `http://localhost:8501`.

---

## 📋 Usage

### Uploading Feedback Data

1. Navigate to **📥 Upload Data** in the sidebar
2. Click **Browse files** and select a CSV file
3. Click **🚀 Process CSV**
4. The pipeline runs: Load → Validate → Clean → Sentiment → Complaints → Suggestions → Topics
5. A summary of processed records is displayed
6. Navigate to any dashboard page to see live analytics

### Sample CSV Format

Your CSV must contain these columns (header names are flexible — the system maps common variants):

| Column | Description | Example |
|--------|-------------|---------|
| Timestamp | Submission timestamp | 2026-01-15 09:30:00 |
| Intern Name | Full name of intern | Alice Johnson |
| Intern ID | Unique intern identifier | VOI001 |
| Email | Email address | alice@example.com |
| College | College name | MIT |
| Batch | Batch identifier | Batch-A |
| Session Name | Training session name | Python Basics |
| Trainer Name | Trainer's name | Dr. Smith |
| Session Date | Date of the session | 2026-01-15 |
| Trainer Rating | 1-5 scale | 5 |
| Session Rating | 1-5 scale | 4 |
| Practical Examples Rating | 1-5 scale | 4 |
| Communication Rating | 1-5 scale | 5 |
| Doubt Clarification Rating | 1-5 scale | 5 |
| Overall Satisfaction Rating | 1-5 scale | 5 |
| Was the session understandable? | Yes/No | Yes |
| Would you attend again? | Yes/No | Yes |
| What did you like the most? | Free text | Great examples |
| What could be improved? | Free text | More practice |
| Any suggestions? | Free text | Add coding challenges |
| Topics you would like to learn | Free text | Machine Learning |

---

## 🛠️ Technologies Used

| Technology | Purpose |
|-----------|---------|
| **Python 3.10+** | Core language |
| **Streamlit** | Web application framework |
| **Pandas** | Data manipulation |
| **Plotly** | Interactive visualizations |
| **SQLite** | Embedded database |
| **NLTK** | Natural language processing (VADER sentiment) |
| **TextBlob** | Text processing utilities |
| **openpyxl** | Excel file export |
| **pytest** | Unit testing |

---

## 🗄️ Database Schema

The application uses SQLite with 7 tables:

- **feedback_raw** — Raw uploaded feedback records
- **feedback_processed** — Cleaned and validated records
- **sentiment_results** — Sentiment analysis output
- **complaints** — Detected complaint categories
- **suggestions** — Extracted suggestion categories
- **topic_requests** — Identified learning topics
- **processing_log** — Pipeline execution audit trail

---

## 📸 Screenshots

> _Screenshots will be added after deployment._

---

## 🔧 Troubleshooting

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError: plotly` | Run `pip install plotly` |
| `ModuleNotFoundError: openpyxl` | Run `pip install openpyxl` |
| `LookupError: vader_lexicon` | Run `python -c "import nltk; nltk.download('vader_lexicon')"` |
| Database locked errors | Close other processes accessing the SQLite file |
| CSV columns not recognized | Check column headers against the mapping in `config/categories.py` |
| Streamlit port conflict | Run `streamlit run app.py --server.port 8502` |

---

## 📄 License

© 2025 Voice of Interns™. All rights reserved.
