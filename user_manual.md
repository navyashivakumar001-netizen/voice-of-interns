# Voice of Interns™ — User Manual

## Getting Started

After launching the application with `streamlit run app.py`, open your browser to **http://localhost:8501**. You'll see the sidebar navigation on the left with 7 pages.

---

## 📥 Upload Data

This is where you begin. Upload a CSV file containing intern training feedback.

### How to Upload

1. Click **Browse files** or drag-and-drop a CSV file
2. The file is saved temporarily for processing
3. Click **🚀 Process CSV** to start the pipeline
4. Watch the progress bar as the system:
   - Loads and parses the CSV
   - Validates data integrity
   - Cleans and normalizes text
   - Runs sentiment analysis
   - Detects complaints
   - Extracts suggestions
   - Identifies requested topics
5. Review the processing summary showing counts for each stage

### CSV Requirements

- File format: `.csv` (UTF-8 encoded)
- Must contain column headers in the first row
- Column names are flexible — the system maps common variants automatically
- Ratings should be on a 1–5 scale
- Yes/No fields accept: Yes, No, Maybe, Y, N

### After Upload

Navigate to any dashboard page using the sidebar. All analytics are computed from the uploaded data and stored in the SQLite database.

---

## 🏠 Executive Overview

High-level summary of all feedback data.

**What you'll see:**
- **KPI Cards** — Total feedback, average ratings, unique trainers/batches, complaint and suggestion counts
- **Sentiment Pie Chart** — Distribution of positive, neutral, and negative sentiment
- **Rating Histogram** — Distribution of overall satisfaction ratings (1–5)

**When empty:** A warning message appears asking you to upload data first.

---

## 👨‍🏫 Trainer Analytics

Compare trainer performance across multiple metrics.

**What you'll see:**
- **KPI Cards** — Total trainers, best-rated trainer, highest average rating
- **Trainer Comparison Bar Chart** — Grouped bars showing average ratings per trainer across 6 metrics
- **Sentiment by Trainer** — Stacked bar chart showing positive/neutral/negative counts per trainer
- **Detail Table** — Full trainer metrics in a sortable table

---

## 📋 Session Analytics

Track session performance over time.

**What you'll see:**
- **KPI Cards** — Total sessions, average ratings
- **Session Rating Trends** — Line chart showing how ratings change over time
- **Session Comparison** — Bar chart comparing satisfaction by session, colored by trainer
- **Detail Table** — Full session metrics

---

## 📦 Batch Analytics

Compare performance across intern batches.

**What you'll see:**
- **KPI Cards** — Total batches, best batch, highest average rating
- **Batch Comparison Bar Chart** — Grouped bars comparing batches across 6 rating dimensions
- **Sentiment by Batch** — Stacked bar chart showing sentiment distribution per batch
- **Detail Table** — Full batch metrics

---

## 🧠 Feedback Intelligence

Deep analytics on sentiment, complaints, suggestions, and topics.

**What you'll see:**
- **KPI Cards** — Counts of sentiment results, complaints, suggestions, and topics
- **Sentiment Distribution** — Donut chart of positive/neutral/negative
- **Complaint Frequency** — Horizontal bar chart of complaint categories (e.g., "Fast Teaching", "Poor Audio")
- **Top Suggestions** — Horizontal bar chart of suggestion categories (e.g., "More Projects", "Interview Questions")
- **Topic Distribution** — Horizontal bar chart of requested learning topics (e.g., "Machine Learning", "Python")

---

## 🔍 Feedback Explorer

Search, filter, and export individual feedback records.

### Filters Available

| Filter | Type | Description |
|--------|------|-------------|
| Trainer | Multi-select | Filter by one or more trainers |
| Batch | Multi-select | Filter by one or more batches |
| Sentiment | Multi-select | Filter by sentiment label |
| Min Rating | Dropdown | Minimum overall satisfaction |
| Max Rating | Dropdown | Maximum overall satisfaction |
| From Date | Date picker | Start of date range |
| To Date | Date picker | End of date range |
| Search | Text input | Free-text search across all feedback fields |

### Viewing Data

- **Column Selector** — Choose which columns to display
- **Sort Controls** — Sort by any column, ascending or descending
- **Statistics** — KPI cards update in real-time based on active filters

### Exporting Data

1. Choose export scope: **Filtered results** or **All records**
2. Click **⬇️ Download CSV** for CSV format
3. Click **⬇️ Download Excel** for Excel format (.xlsx)

---

## Tips & Best Practices

1. **Upload data incrementally** — The system detects duplicates by feedback ID and skips them
2. **Check the Feedback Intelligence page** after each upload to spot new complaints or trending topics
3. **Use the Explorer's search** to find specific feedback text across all fields
4. **Export filtered data** for offline analysis or reporting
5. **Compare batches and trainers** side-by-side to identify best practices

---

## Troubleshooting

| Symptom | Solution |
|---------|----------|
| "No processed feedback found" | Upload and process a CSV file first |
| Charts not rendering | Ensure `plotly` is installed: `pip install plotly` |
| Excel export button missing | Install `openpyxl`: `pip install openpyxl` |
| CSV columns not mapping | Check that your header names match common variants (see `config/categories.py`) |
| Duplicate data on re-upload | Expected behavior — duplicates are detected and skipped |
