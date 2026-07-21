# Voice of Interns™ — Architecture Guide

## Overview

Voice of Interns™ follows a **layered architecture** with clear separation of concerns:

```
┌─────────────────────────────────────────────────┐
│                  Streamlit UI                    │
│           (app.py + dashboard/*.py)              │
├─────────────────────────────────────────────────┤
│              Analytics Services                  │
│  sentiment_analyzer │ complaint │ suggestion │   │
│  sentiment_service  │ topic     │            │   │
├─────────────────────────────────────────────────┤
│             Data Pipeline                        │
│      csv_loader → validator → cleaner            │
├─────────────────────────────────────────────────┤
│           Database Repository                    │
│              (repository.py)                     │
├─────────────────────────────────────────────────┤
│              SQLite Database                     │
│            (intern_insight.db)                   │
└─────────────────────────────────────────────────┘
```

## Data Flow

```
CSV Upload
    │
    ▼
csv_loader.py ──→ feedback_raw (SQLite)
    │
    ▼
validator.py ──→ updates processing_status
    │
    ▼
cleaner.py ──→ feedback_processed (SQLite)
    │
    ├──→ sentiment_analyzer.py ──→ sentiment_results
    ├──→ complaint_service.py  ──→ complaints
    ├──→ suggestion_service.py ──→ suggestions
    └──→ topic_service.py      ──→ topic_requests
```

## Module Responsibilities

### Presentation Layer (`dashboard/`)
- Each dashboard file is self-contained
- Queries SQLite directly via `database.db.get_connection()`
- Returns Plotly figures rendered via `st.plotly_chart()`
- No business logic — pure data visualization

### Service Layer (`services/` + `analytics/`)
- `analytics/sentiment_analyzer.py` — Rule-based sentiment (primary, used by app.py)
- `services/sentiment_service.py` — VADER-based sentiment (alternative)
- `services/complaint_service.py` — Keyword-based complaint detection
- `services/suggestion_service.py` — Keyword-based suggestion extraction
- `services/topic_service.py` — Alias-based topic matching
- All services use LEFT JOIN queries to process only new records (idempotent)

### Data Pipeline (`ingestion/` + `cleaning/`)
- `csv_loader.py` — Parses CSV, maps columns, inserts into `feedback_raw`
- `validator.py` — Validates required fields, data types, rating ranges
- `cleaner.py` — Normalizes text, converts ratings, populates `feedback_processed`

### Data Access (`database/`)
- `db.py` — Connection management, schema initialization
- `repository.py` — All CRUD operations via parameterized queries
- `schema.sql` — DDL for all 7 tables with indexes and constraints

### Configuration (`config/`)
- `settings.py` — App name, version, paths, logging setup
- `categories.py` — Complaint/suggestion keywords, topic aliases, column mappings

## Database Schema

| Table | Purpose | Key Relationships |
|-------|---------|-------------------|
| `feedback_raw` | Raw CSV data | Source of truth |
| `feedback_processed` | Cleaned data | FK → feedback_raw |
| `sentiment_results` | Sentiment scores | FK → feedback_processed |
| `complaints` | Complaint categories | FK → feedback_processed |
| `suggestions` | Suggestion categories | FK → feedback_processed |
| `topic_requests` | Requested topics | FK → feedback_processed |
| `processing_log` | Audit trail | References feedback_id |

## Key Design Decisions

1. **SQLite over PostgreSQL** — Zero-config deployment; suitable for single-user analytics
2. **Rule-based NLP over ML** — Explainable, configurable, no training data required
3. **Idempotent services** — LEFT JOIN queries ensure re-running services skips already-processed records
4. **Parameterized queries** — All SQL uses `?` placeholders to prevent injection
5. **Configurable taxonomies** — All keywords in `config/categories.py` for easy updates
