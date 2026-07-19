"""
Voice of Interns™ — Centralized Settings

Loads configuration from environment variables (.env file) and provides
application-wide defaults. All paths are resolved relative to PROJECT_ROOT.
"""

import os
import logging
from pathlib import Path
from dotenv import load_dotenv

# ── Resolve project root (two levels up from this file) ──────────────
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# ── Load .env from project root ─────────────────────────────────────
_env_path = PROJECT_ROOT / ".env"
if _env_path.exists():
    load_dotenv(_env_path)
else:
    # Fall back to .env.example so the app can still boot
    _example = PROJECT_ROOT / ".env.example"
    if _example.exists():
        load_dotenv(_example)

# ── Application ──────────────────────────────────────────────────────
APP_NAME: str = os.getenv("APP_NAME", "Voice of Interns")
APP_VERSION: str = "1.0.0"
APP_ENV: str = os.getenv("APP_ENV", "development")
LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO").upper()

# ── Paths ────────────────────────────────────────────────────────────
DB_PATH: Path = PROJECT_ROOT / os.getenv("DB_PATH", "data/intern_insight.db")
RAW_DATA_DIR: Path = PROJECT_ROOT / os.getenv("RAW_DATA_DIR", "data/raw")
PROCESSED_DATA_DIR: Path = PROJECT_ROOT / os.getenv("PROCESSED_DATA_DIR", "data/processed")
LOG_DIR: Path = PROJECT_ROOT / "logs"
EXPORTS_DIR: Path = PROJECT_ROOT / "reports" / "exports"

# ── Google Sheets (Phase 12) ─────────────────────────────────────────
GOOGLE_SHEETS_CREDENTIALS_FILE: str = os.getenv("GOOGLE_SHEETS_CREDENTIALS_FILE", "")
GOOGLE_SHEET_ID: str = os.getenv("GOOGLE_SHEET_ID", "")
GOOGLE_SHEET_NAME: str = os.getenv("GOOGLE_SHEET_NAME", "")

# ── Trainer Performance Score Weights ────────────────────────────────
# Configurable weights for the composite trainer performance score.
# Keys map to normalised metric names; values are percentages (must sum to 100).
TRAINER_SCORE_WEIGHTS: dict[str, float] = {
    "trainer_rating": 30.0,
    "communication_rating": 20.0,
    "practical_examples_rating": 20.0,
    "overall_satisfaction_rating": 15.0,
    "positive_sentiment_pct": 15.0,
}

# ── Rating Thresholds ────────────────────────────────────────────────
RATING_MIN: int = 1
RATING_MAX: int = 5

# ── Sentiment Labels ────────────────────────────────────────────────
SENTIMENT_LABELS: list[str] = ["Positive", "Neutral", "Negative"]


# ── Ensure required directories exist ────────────────────────────────
def ensure_directories() -> None:
    """Create data, log, and export directories if they do not exist."""
    for d in (RAW_DATA_DIR, PROCESSED_DATA_DIR, LOG_DIR, EXPORTS_DIR, DB_PATH.parent):
        d.mkdir(parents=True, exist_ok=True)


# ── Logging Setup ────────────────────────────────────────────────────
def setup_logging() -> logging.Logger:
    """
    Configure centralized logging for the application.

    Returns the root 'voi' logger that all modules should use via:
        logger = logging.getLogger("voi.<module_name>")
    """
    ensure_directories()

    log_format = (
        "%(asctime)s | %(levelname)-8s | %(name)-30s | %(message)s"
    )
    date_format = "%Y-%m-%d %H:%M:%S"

    log_file = LOG_DIR / "voi.log"

    # Root 'voi' logger
    logger = logging.getLogger("voi")
    if logger.handlers:
        # Already configured (e.g. Streamlit hot-reload)
        return logger

    logger.setLevel(getattr(logging, LOG_LEVEL, logging.INFO))

    # Console handler
    console = logging.StreamHandler()
    console.setLevel(logging.INFO)
    console.setFormatter(logging.Formatter(log_format, datefmt=date_format))
    logger.addHandler(console)

    # File handler
    try:
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(logging.Formatter(log_format, datefmt=date_format))
        logger.addHandler(file_handler)
    except OSError:
        logger.warning("Could not create log file at %s", log_file)

    return logger
