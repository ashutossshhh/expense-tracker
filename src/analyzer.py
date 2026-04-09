# ============================================================
# analyzer.py — All analysis functions.
# Takes the cleaned expense/income dataframes and returns
# summary tables ready for the dashboard.
# ============================================================

import pandas as pd
import numpy as np
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config


def monthly_summary(expense_df, income_df):
    """
    Returns total spending and income per month,
    plus savings amount and savings rate.
    """
    # Group expenses by month and sum amounts
    monthly_exp = (
        expense_df.groupby("month_order")["amount"]
        .sum()
        .reset_index()
        .rename(columns={"amount": "total_spent"})
    )

    # Group income by month
    income_df = income_df.copy()
    income_df["month_order"] = income_df["date"].dt.to_period("M")
    monthly_inc = (
        income_df.groupby("month_order")["amount"]
        .sum()
        .reset_index()
        .rename(columns={"amount": "total_income"})
    )

    # Merge income and expenses side by side
    summary = monthly_exp.merge(monthly_inc, on="month_order", how="left")
    summary["total_income"] = summary["total_income"].fillna(0)

    # Calculate savings and savings rate
    summary["savings"] = summary["total_income"] - summary["total_spent"]
    summary["savings_rate"] = (
        (summary["savings"] / summary["total_income"]) * 100
    ).round(1)

    # Convert month_order back to readable string
    summary["month"] = summary["month_order"].dt.strftime("%b %Y")
    summary = summary.drop("month_order", axis=1)

    return summary


def category_summary(expense_df):
    """
    Returns total spending per category across all months.
    """
    cat_summary = (
        expense_df.groupby("category")["amount"]
        .sum()
        .reset_index()
        .rename(columns={"amount": "total_spent"})
        .sort_values("total_spent", ascending=False)
    )

    return cat_summary
    


def monthly_category_breakdown(expense_df):
    """
    Returns spending per category per month.
    Useful for seeing how each category trends over time.
    """
    breakdown = (
        expense_df.groupby(["month_order", "month", "category"])["amount"]
        .sum()
        .reset_index()
        .sort_values(["month_order", "amount"], ascending=[True, False])
    )
    return breakdown


def detect_anomalies(expense_df):
    """
    Flags unusually large transactions using IQR method.
    IQR = Interquartile Range — a standard statistical technique
    to find outliers without being thrown off by extreme values.
    """
    Q1 = expense_df["amount"].quantile(0.25)  # 25th percentile
    Q3 = expense_df["amount"].quantile(0.75)  # 75th percentile
    IQR = Q3 - Q1

    # Anything above Q3 + 1.5*IQR is considered an outlier
    upper_bound = Q3 + (1.5 * IQR)

    anomalies = expense_df[expense_df["amount"] > upper_bound].copy()
    anomalies = anomalies.sort_values("amount", ascending=False)

    return anomalies[["date", "category", "description", "amount"]]


def food_analysis(expense_df):
    """
    Deep dive into food spending.
    Tags each food transaction as protein, dairy, eating out,
    snacks, or groceries using keyword matching.
    """
    food_df = expense_df[expense_df["category"] == "Food"].copy()

    # Keyword-based sub-category tagger
    def tag_food(description):
        desc = description.lower()
        if any(w in desc for w in ["chicken", "egg", "mutton", "fish", "liver"]):
            return "Protein"
        elif any(w in desc for w in ["milk", "curd", "butter", "paneer", "cheese"]):
            return "Dairy"
        elif any(w in desc for w in ["paratha", "biryani", "dosa", "dinner",
                                      "roti", "rice", "chai", "irani"]):
            return "Eating out"
        elif any(w in desc for w in ["biscuit", "bourbon", "chocolate", "sweets",
                                      "ice cream", "brownie", "pastry", "sprite",
                                      "mirinda", "boost", "horlicks"]):
            return "Snacks & drinks"
        elif any(w in desc for w in ["protein", "oats", "yogabar", "dates",
                                      "coconut", "banana", "carrot"]):
            return "Health food"
        else:
            return "Groceries"

    food_df["food_type"] = food_df["description"].apply(tag_food)

    # Summary by food type
    food_summary = (
        food_df.groupby("food_type")["amount"]
        .sum()
        .reset_index()
        .sort_values("amount", ascending=False)
    )

    return food_df, food_summary


def payment_method_summary(expense_df):
    """
    Shows how much was spent via Credit Card vs Cash/UPI.
    """
    pm_summary = (
        expense_df.groupby("payment_method")["amount"]
        .agg(["sum", "count"])
        .reset_index()
        .rename(columns={"sum": "total_spent", "count": "num_transactions"})
        .sort_values("total_spent", ascending=False)
    )
    return pm_summary


def top_transactions(expense_df, n=10):
    """Returns the n largest single transactions."""
    return (
        expense_df.nlargest(n, "amount")
        [["date", "category", "description", "amount"]]
        .reset_index(drop=True)
    )


if __name__ == "__main__":
    from loader import load_all_csvs
    from cleaner import clean

    print("Loading and cleaning...")
    raw_df = load_all_csvs()
    income_df, expense_df = clean(raw_df)

    print("\n── Monthly Summary ──")
    print(monthly_summary(expense_df, income_df).to_string())

    print("\n── Category Summary ──")
    print(category_summary(expense_df).to_string())

    print("\n── Anomalies ──")
    print(detect_anomalies(expense_df).to_string())

    print("\n── Food Breakdown ──")
    _, food_summary = food_analysis(expense_df)
    print(food_summary.to_string())

    print("\n── Payment Methods ──")
    print(payment_method_summary(expense_df).to_string())

    print("\n── Top 10 Transactions ──")
    print(top_transactions(expense_df).to_string())
