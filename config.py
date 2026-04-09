# ============================================================
# config.py — Your personal settings for the expense tracker
# This is the only file you need to edit regularly.
# Everything else in the project reads from here.
# ============================================================


# ── 1. FILE SETTINGS ────────────────────────────────────────
# Where your raw CSVs live (the folder you drop new files into)
RAW_DATA_DIR = "data/raw"

# Where the cleaned master file gets saved
PROCESSED_DATA_DIR = "data/processed"

# Where the final HTML dashboard gets saved
OUTPUT_DIR = "output"


# ── 2. COLUMN NAME MAP ──────────────────────────────────────
# Monee exports CSVs with these exact column names.
# If Monee ever changes their export format, just update here.
COLUMN_MAP = {
    "Account name": "account",
    "Category":     "category",
    "Description":  "description",
    "Person":       "person",
    "Date":         "date",
    "Amount":       "amount",
    "Recurring":    "recurring",
    "Payment status": "status",
}


# ── 3. CATEGORY FIXES ───────────────────────────────────────
# Sometimes Monee logs things in the wrong category.
# Format: "Wrong description keyword" → correct category
# The cleaner will scan each transaction's description and fix it.
CATEGORY_FIXES = {
    "Clothes Washing":  "Body care",   # was logged under Food
    "Clothes Wash":     "Body care",
    "Tide":             "Body care",
}


# ── 4. CATEGORIES TO EXCLUDE ────────────────────────────────
# These are NOT real expenses — they're credit card bill payments
# (money you already counted when you swiped the card).
# Including them would double-count your spending.
EXCLUDE_CATEGORIES = [
    "Credit Card",
]


# ── 5. INCOME CATEGORIES ────────────────────────────────────
# Rows with these categories are INCOME, not expenses.
# The pipeline will separate them automatically.
INCOME_CATEGORIES = [
    "Salary",
    "Other income",
    "Debt",         # money received (like from Choti)
]



# ── 6. FIXED EXPENSES ───────────────────────────────────────
# These happen every month, same amount. We separate them
# from variable spend so your analysis isn't skewed.
FIXED_CATEGORIES = [
    "Housing",   # rent
    "Phone",     # recharge
    "Mom❤️",     # monthly transfer to mum
]


# ── 7. PAYMENT METHOD LABELS ────────────────────────────────
PAYMENT_LABELS = {
    "Credit Card": "Credit Card",
    "Ashutosh":    "Cash / UPI",
}