# Voice of Interns™ — Installation Guide

## System Requirements

| Requirement | Minimum |
|------------|---------|
| Python | 3.10 or higher |
| RAM | 2 GB |
| Disk Space | 500 MB |
| OS | Windows 10+, macOS 12+, Ubuntu 20.04+ |

## Step-by-Step Installation

### 1. Install Python

Download Python from [python.org](https://www.python.org/downloads/) and ensure it's on your PATH.

Verify installation:
```bash
python --version    # Should show 3.10+
pip --version       # Should show pip 23+
```

### 2. Clone or Download the Project

```bash
git clone <repository-url>
cd voice-of-interns
```

Or download and extract the ZIP file.

### 3. Create a Virtual Environment

```bash
# Create
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (macOS/Linux)
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `streamlit` — Web application framework
- `pandas` — Data manipulation
- `numpy` — Numerical operations
- `plotly` — Interactive charts
- `python-dotenv` — Environment configuration
- `textblob` — Text processing
- `nltk` — Natural language toolkit (VADER sentiment)
- `openpyxl` — Excel file export
- `pytest` — Testing framework

### 5. Download NLTK Data (Optional)

If you plan to use the VADER sentiment service:
```bash
python -c "import nltk; nltk.download('vader_lexicon', quiet=True)"
```

### 6. Verify Installation

```bash
# Compile check
python -m compileall . -q

# Run tests
pytest -v
```

All 17 tests should pass.

### 7. Launch the Application

```bash
streamlit run app.py
```

Open your browser to `http://localhost:8501`.

## Configuration

### Environment Variables (Optional)

Create a `.env` file in the project root:

```env
VOI_APP_ENV=production
VOI_DB_PATH=data/intern_insight.db
VOI_LOG_LEVEL=INFO
```

### Custom Port

```bash
streamlit run app.py --server.port 8502
```

### Headless Mode (Server Deployment)

```bash
streamlit run app.py --server.headless true --server.port 80
```

## Upgrading

```bash
git pull origin main
pip install -r requirements.txt --upgrade
streamlit run app.py
```

The database schema is auto-created on startup. No manual migrations are needed.

## Uninstallation

```bash
deactivate              # Exit virtual environment
rm -rf venv/            # Remove virtual environment
rm data/intern_insight.db  # Remove database (optional)
```
