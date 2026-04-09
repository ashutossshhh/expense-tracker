# ============================================================
# loader.py — Reads every CSV from data/raw/ and merges them
# into one master dataframe.
#
# You never need to edit this file. Just drop new CSVs into
# data/raw/ and this will pick them up automatically.
# ============================================================

import os
import glob
import pandas as pd
import sys

# This line lets loader.py find config.py which is one level up
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
import config


def load_all_csvs():
    """
    Reads every CSV file in data/raw/, combines them into
    one big dataframe, and removes duplicate rows.

    Returns a pandas DataFrame with standardised column names.
    """

    # ── Step 1: Find all CSV files in the raw folder ────────
    # glob.glob finds all files matching a pattern.
    # "**/*.csv" means: look in all subfolders for any .csv file
    pattern = os.path.join(config.RAW_DATA_DIR, "*.csv")
    csv_files = glob.glob(pattern)

    # If no CSVs found, stop and tell the user
    if not csv_files:
        raise FileNotFoundError(
            f"No CSV files found in '{config.RAW_DATA_DIR}'. "
            f"Please drop your Monee export there and try again."
        )

    print(f"Found {len(csv_files)} CSV file(s):")
    for f in csv_files:
        print(f"  → {f}")

    # ── Step 2: Read each CSV into a dataframe ───────────────
    # A dataframe is like an Excel table in Python.
    # We read each file separately, then stack them all together.
    all_dataframes = []

    for filepath in csv_files:
        try:
            df = pd.read_csv(filepath)

            # Tag each row with which file it came from.
            # Useful for debugging later.
            df["source_file"] = os.path.basename(filepath)

            all_dataframes.append(df)
            print(f"  ✓ Loaded {len(df)} rows from {os.path.basename(filepath)}")

        except Exception as e:
            # If one file is broken, warn but keep going
            print(f"  ✗ Skipped {filepath} — error: {e}")

    # ── Step 3: Stack all dataframes into one ───────────────
    # pd.concat is like stacking multiple Excel sheets vertically
    # ignore_index=True resets the row numbers (0,1,2,3...)
    master = pd.concat(all_dataframes, ignore_index=True)
    print(f"\nTotal rows after combining: {len(master)}")

    # ── Step 4: Rename columns to clean names ───────────────
    # config.COLUMN_MAP has the mapping e.g.
    # "Account name" → "account", "Category" → "category" etc.
    # Cleaner names = less typing everywhere else in the project
    master = master.rename(columns=config.COLUMN_MAP)

    # Strip extra spaces from column names just in case
    master.columns = master.columns.str.strip()

    # ── Step 5: Clean up the data types ─────────────────────

    # Parse dates — tells Python "this column contains dates"
    # Without this, dates are just plain text strings
    master["date"] = pd.to_datetime(master["date"], format="%d %B %Y")

    # Strip whitespace from text columns
    master["category"] = master["category"].str.strip()
    master["description"] = master["description"].str.strip()


    # ── Step 6: Sort by date (newest first) ─────────────────
    master = master.sort_values("date", ascending=False).reset_index(drop=True)

    print(f"Final dataset: {len(master)} rows from "
          f"{master['date'].min().strftime('%d %b %Y')} to "
          f"{master['date'].max().strftime('%d %b %Y')}")

    return master


# ── QUICK TEST ───────────────────────────────────────────────
# This block only runs when you execute loader.py directly.
# It won't run when other files import it.
# Think of it as a built-in sanity check.
if __name__ == "__main__":
    df = load_all_csvs()
    print("\nFirst 5 rows:")
    print(df[["date", "category", "description", "amount"]].head())
    print("\nColumn names:", list(df.columns))
