import pandas as pd

from dashboard.config import CONTRACTS, DATA_PATH

COLUMNS = ("customer_id", "tenure_months", "monthly_charges", "support_calls", "contract", "churned")


def load_data(path=DATA_PATH):
    data = pd.read_csv(path)
    if set(data.columns) != set(COLUMNS) or data.empty or data.isna().any().any():
        raise ValueError("Expected a nonempty customer CSV with all six fields and no missing values.")
    for col in ("customer_id", "tenure_months", "monthly_charges", "support_calls", "churned"):
        if not pd.api.types.is_integer_dtype(data[col]) or data[col].lt(0).any():
            raise ValueError(f"{col} must contain nonnegative integers.")
    if (not data.customer_id.is_unique or data.customer_id.eq(0).any() or data.tenure_months.eq(0).any()
            or not data.contract.isin(CONTRACTS).all() or not data.churned.isin([0, 1]).all()):
        raise ValueError("Check customer ID uniqueness, contract categories and binary churn codes.")
    return data[list(COLUMNS)]
