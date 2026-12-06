from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "customers.csv"
CONTRACTS = ("Month-to-month", "One year")
FEATURES = {"tenure_months": "Tenure (months)", "monthly_charges": "Monthly charges",
            "support_calls": "Support calls", "churned": "Churn status"}
SMALL_N = 20
MIN_DISPLAY_N = 5
NAVY, TEAL, CORAL = "#142840", "#087F78", "#B94350"
