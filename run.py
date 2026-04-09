# ============================================================
# run.py — Single entry point for the entire pipeline.
# Every month, just drop your new CSV into data/raw/ and run:
#   python3 run.py
# ============================================================

import sys
import os

# Add src/ to the path so Python can find our modules
sys.path.append(os.path.join(os.path.dirname(__file__), "src"))

from loader import load_all_csvs
from cleaner import clean
from analyzer import (
    monthly_summary,
    category_summary,
    detect_anomalies,
    food_analysis,
    payment_method_summary,
    top_transactions,
)
from dashboard import generate


def main():
    print("=" * 50)
    print("  Expense Tracker Pipeline")
    print("=" * 50)

    # ── Step 1: Load ─────────────────────────────────────────
    print("\n[1/4] Loading CSVs...")
    raw_df = load_all_csvs()
    if raw_df is None:
        sys.exit(1)  # Stop if no data found

    # ── Step 2: Clean ────────────────────────────────────────
    print("\n[2/4] Cleaning data...")
    income_df, expense_df = clean(raw_df)

    # ── Step 3: Analyse ──────────────────────────────────────
    print("\n[3/4] Running analysis...")
    monthly_df       = monthly_summary(expense_df, income_df)
    category_df      = category_summary(expense_df)
    anomalies_df     = detect_anomalies(expense_df)
    food_df, food_summary_df = food_analysis(expense_df)
    payment_df       = payment_method_summary(expense_df)
    top_df           = top_transactions(expense_df)
    print("  All analyses complete")

    # ── Step 4: Generate dashboard ───────────────────────────
    print("\n[4/4] Generating dashboard...")
    path = generate(
        income_df, expense_df, monthly_df, category_df,
        anomalies_df, food_summary_df, payment_df, top_df
    )

    # ── Done ─────────────────────────────────────────────────
    print("\n" + "=" * 50)
    print("  Done!")
    print(f"  Opening dashboard...")
    print("=" * 50)

    # Automatically open the dashboard in browser
    os.system(f"open {path}")


if __name__ == "__main__":
    main()
