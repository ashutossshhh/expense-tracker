# Expense Tracker Pipeline

An automated personal finance analytics pipeline that transforms raw CSV exports from Monee into an interactive HTML dashboard.

## What it does
- Ingests monthly CSV exports and merges them into a master dataset
- Cleans and classifies transactions (fixed vs variable, payment method)
- Detects spending anomalies using the IQR statistical method
- Tags food transactions into sub-categories using keyword extraction
- Generates a self-contained HTML dashboard with charts and tables

## Tech stack
Python, pandas, Chart.js

## How to run
1. Drop your Monee CSV export into `data/raw/`
2. Run `python3 run.py`
3. Dashboard auto-opens in your browser

## Project structure
- `src/loader.py` — reads and merges all CSVs
- `src/cleaner.py` — fixes categories, splits income and expenses
- `src/analyzer.py` — monthly summaries, anomaly detection, food analysis
- `src/dashboard.py` — generates HTML report
- `config.py` — all personal settings in one place
- `run.py` — single entry point
