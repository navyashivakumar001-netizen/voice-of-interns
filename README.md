# 🎓 Voice of Interns™

**Enterprise Training Feedback & Learning Analytics Platform**

Voice of Interns™ transforms raw internship training feedback into structured analytics, actionable insights, interactive dashboards, and management-ready reports.

---

## ✨ Features (planned)

| Phase | Feature | Status |
|-------|---------|--------|
| 1 | Project foundation & Streamlit shell | ✅ Done |
| 2 | Sample dataset generation | ⬜ Pending |
| 3 | SQLite database layer | ⬜ Pending |
| 4 | CSV ingestion pipeline | ⬜ Pending |
| 5 | Data cleaning & validation | ⬜ Pending |
| 6 | Sentiment analysis | ⬜ Pending |
| 7 | Complaint detection | ⬜ Pending |
| 8 | Suggestion analysis | ⬜ Pending |
| 9 | Topic recommendation analysis | ⬜ Pending |
| 10 | KPI analytics (trainer / session / batch) | ⬜ Pending |
| 11 | Interactive Streamlit dashboard | ⬜ Pending |
| 12 | Google Sheets integration | ⬜ Pending |
| 13 | Reporting & export | ⬜ Pending |
| 14 | Final QA | ⬜ Pending |

---

## 🛠 Technology Stack

- **Language:** Python 3.11+
- **Frontend:** Streamlit
- **Visualization:** Plotly
- **Database:** SQLite
- **NLP:** TextBlob + rule-based hybrid
- **Config:** python-dotenv

---

## 🚀 Quick Start

### 1. Clone the repository

```bash
git clone <repo-url>
cd "voice of interns"
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS / Linux
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment

```bash
copy .env.example .env       # Windows
# cp .env.example .env       # macOS / Linux
```

Edit `.env` with any custom paths or credentials.

### 5. Run the application

```bash
streamlit run app.py
```

The dashboard will open at **http://localhost:8501**.

---

## 📁 Project Structure

```
Voice_of_Interns/
├── app.py                   # Streamlit entry-point
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
│
├── config/
│   ├── settings.py          # Centralized configuration & logging
│   └── categories.py        # Complaint / suggestion / topic taxonomies
│
├── ingestion/               # CSV & Google Sheets data loading
├── cleaning/                # Text cleaning & validation
├── analytics/               # Sentiment, complaints, suggestions, KPIs
├── database/                # SQLite schema & repository
├── dashboard/               # Streamlit UI pages
├── reports/                 # Export & report generation
│   └── exports/
│
├── data/
│   ├── raw/                 # Raw imported data
│   └── processed/           # Processed analytics output
│
├── logs/                    # Application logs
└── tests/                   # pytest test suite
```

---

## 🔒 Security Notes

- Never commit `.env`, `credentials.json`, or API keys.
- Intern PII is stored only locally in SQLite.
- All sensitive files are listed in `.gitignore`.

---

## 📄 License

Internal use only. © 2025 Voice of Interns™
