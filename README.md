# Test Data Manager

A Python desktop application for loading, filtering, validating, and exporting test data sets. Built with Tkinter for use in lab environments and on developer laptops — no browser or server required.

Designed for testers who need to manage, inspect, and prepare test data without writing code.

---

## Features

| Feature | Description |
|---|---|
| **Load CSV / JSON** | Import test datasets from CSV or JSON files with automatic column detection |
| **Filter & Search** | Filter by any column and value — case-insensitive partial matching |
| **Validate** | Detect null values, empty strings, and duplicate records with one click |
| **Statistics** | Compute count, min, max, mean, unique value count per column |
| **Null Handling** | Keep, drop, or fill null/empty values in batch |
| **Export CSV** | Export filtered dataset to CSV |
| **Export JSON** | Export with metadata (exported_at, count, records) |
| **HTML Report** | Generate a styled quality report with validation summary, stats table, and data preview |

---

## Screenshot

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│  Test Data Manager          Load · Filter · Validate · Export                   │
├──────────────────────────────────────────────────────────────────────────────────┤
│ [📂 Load CSV] [📂 Load JSON] [🔍 Validate] [📊 Stats] [🗑 Clear]  [⬇ Export]   │
├───────────────────┬──────────────────────────────────────────────────────────────┤
│  Filters          │  Data Preview                                    10 rows shown│
│                   │──────────────────────────────────────────────────────────────│
│  Filter Column:   │  id │ name          │ age │ department  │ salary │ status    │
│  [All Columns ▼]  │──────────────────────────────────────────────────────────────│
│                   │   1 │ Alice Johnson │  28 │ Engineering │  75000 │ active    │
│  Filter Value:    │   2 │ Bob Smith     │  34 │ QA          │  65000 │ active    │
│  [____________]   │   3 │ Charlie Brown │  22 │ Engineering │  55000 │ active    │
│                   │   4 │ Diana Prince  │  29 │ DevOps      │  80000 │ active    │
│  [Apply Filter]   │   5 │ Eve Wilson    │     │ QA          │  60000 │ inactive  │
│  [Reset]          │  ...                                                          │
│                   │                                                               │
│  Null Handling:   │                                                               │
│  ● Keep nulls     │                                                               │
│  ○ Drop nulls     │                                                               │
│  ○ Fill with N/A  │                                                               │
│                   │                                                               │
│  Records: 10/10   │                                                               │
├───────────────────┴──────────────────────────────────────────────────────────────┤
│  ✅ Loaded 10 records from employees.csv                                          │
└──────────────────────────────────────────────────────────────────────────────────┘
```

---

## Project Structure

```
test-data-manager/
├── src/
│   ├── app.py              # Tkinter GUI — main window, toolbar, table, filters
│   ├── data_processor.py   # Core logic: load, filter, validate, deduplicate, stats
│   └── exporter.py         # CSV, JSON, HTML report exporters
├── sample_data/
│   └── employees.csv       # Sample dataset to try immediately
├── main.py                 # Entry point
└── requirements.txt
```

---

## Quick Start

```bash
# Clone
git clone https://github.com/Bhagyasrimaddisetty/test-data-manager
cd test-data-manager

# Install dependencies (only standard library + pytest)
pip install -r requirements.txt

# Run the application
python main.py
```

No additional dependencies required — uses Python's built-in `tkinter`, `csv`, and `json` modules.

---

## Usage

**Load data:**
- Click `📂 Load CSV` or `📂 Load JSON`
- Select your file — the table populates automatically

**Filter data:**
- Choose a column from the dropdown
- Type a value in the filter box
- Click `Apply Filter` — shows only matching rows

**Validate:**
- Click `🔍 Validate` — shows a popup with null count, empty string count, duplicate count, and pass/fail status

**Handle nulls:**
- Select `Keep`, `Drop`, or `Fill with N/A` in the Null Handling section
- Click `Apply Null Handling` — modifies the dataset in memory

**Export:**
- `⬇ Export CSV` — saves filtered data as CSV
- `⬇ Export JSON` — saves filtered data as JSON with metadata
- `📝 Report` — generates a styled HTML quality report

---

## Supported Input Formats

**CSV:** Standard comma-separated files with a header row.

**JSON:** Two formats supported:
```json
[{"id": 1, "name": "Alice"}, ...]
```
or:
```json
{"records": [{"id": 1, "name": "Alice"}, ...]}
```

---

## Tech Stack

| Component | Technology |
|---|---|
| GUI Framework | Python Tkinter (built-in, no install needed) |
| Data Processing | Pure Python — `csv`, `json`, `collections` |
| CSV/JSON Export | Python standard library |
| HTML Reports | Generated Python string templates |
| Testing | pytest |

---

## Key Design Decisions

- **Zero external dependencies for the app** — runs on any machine with Python 3.10+, no pip installs needed for core functionality
- **Separation of concerns** — GUI (`app.py`), data logic (`data_processor.py`), and output (`exporter.py`) are independent modules
- **In-memory processing** — all operations run on the loaded dataset in memory; original file is never modified
- **Non-destructive filtering** — `current_data` always holds the full dataset; `filtered_data` holds the current view
