# ============================================================
# cleaner.py — Takes the raw merged dataframe from loader.py
# and fixes known issues, then splits it into income + expenses.
# ============================================================

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config


def clean(df):
    """
    Main cleaning function. Receives the raw merged dataframe,
    returns a cleaned version ready for analysis.
    """

    df = df.copy()  # Never modify the original — always work on a copy

    # ── Step 1: Fix miscategorised transactions ──────────────
    # We scan each row's description. If it matches a known
    # bad entry in config.CATEGORY_FIXES, we correct it.
    def fix_category(row):
        for keyword, correct_category in config.CATEGORY_FIXES.items():
            if keyword.lower() in row["description"].lower():
                return correct_category
        return row["category"]  # No fix needed, keep original

    df["category"] = df.apply(fix_category, axis=1)
    # axis=1 means "apply this function row by row" (not column by column)

    # ── Step 2: Remove credit card bill payments ─────────────
    # These are NOT real expenses — they're just paying off your
    # card balance. The actual spending was already recorded
    # when you swiped the card. Keeping these would double-count.
    before = len(df)
    df = df[~df["category"].isin(config.EXCLUDE_CATEGORIES)]
    removed = before - len(df)
    print(f"  Removed {removed} credit card payment rows (double-count prevention)")

    # ── Step 3: Split income and expenses ───────────────────
    # Positive amounts = money coming IN (salary, gifts, debt received)
    # Negative amounts = money going OUT (expenses)
    income_df = df[df["amount"] > 0].copy()
    expense_df = df[df["amount"] < 0].copy()

    # Make expense amounts positive for easier reading
    # -150 becomes 150 — easier to sum and display
    expense_df["amount"] = expense_df["amount"].abs()

    # ── Step 4: Add helper columns to expenses ───────────────

    # Month column — useful for grouping by month later
    # "2026-02-14" becomes "Feb 2026"
    expense_df["month"] = expense_df["date"].dt.strftime("%b %Y")

    # Month number — for sorting months in correct order
    expense_df["month_order"] = expense_df["date"].dt.to_period("M")

    # Fixed vs Variable flag
    expense_df["expense_type"] = expense_df["category"].apply(
        lambda cat: "Fixed" if cat in config.FIXED_CATEGORIES else "Variable"
    )
    # lambda is a tiny one-line function. This one says:
    # "if the category is in our fixed list, label it Fixed, else Variable"

    # Week number — useful for weekly spending patterns
    expense_df["week"] = expense_df["date"].dt.isocalendar().week

    # Day of week — Monday=0, Sunday=6
    expense_df["day_of_week"] = expense_df["date"].dt.day_name()

    # Payment method — Credit Card vs Cash/UPI
    expense_df["payment_method"] = expense_df["person"].map(config.PAYMENT_LABELS).fillna("Other")

    print(f"  Income rows: {len(income_df)}")
    print(f"  Expense rows: {len(expense_df)}")

    return income_df, expense_df


def summarise_income(income_df):
    """
    Breaks down income by category so we can separate
    salary from debt received from gifts etc.
    """
    summary = income_df.groupby("category")["amount"].sum().sort_values(ascending=False)
    return summary


if __name__ == "__main__":
    # Test cleaner.py standalone
    from loader import load_all_csvs

    print("Loading data...")
    raw_df = load_all_csvs()

    print("\nCleaning data...")
    income_df, expense_df = clean(raw_df)

    print("\n── Income summary ──")
    print(summarise_income(income_df))

    print("\n── Expense sample ──")
    print(expense_df[["date", "category", "description", "amount", "expense_type"]].head(10))

    print("\n── Expense types ──")
    print(expense_df["expense_type"].value_counts())
