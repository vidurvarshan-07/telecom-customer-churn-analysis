from dashboard.config import CONTRACTS

RANGES = {"tenure_months": "Tenure (months)", "monthly_charges": "Monthly charges",
          "support_calls": "Support calls"}
STATUSES = {"Retained": 0, "Churned": 1}


def defaults(data):
    return {"contract": list(CONTRACTS), "status": list(STATUSES),
            **{field: (int(data[field].min()), int(data[field].max())) for field in RANGES}}


def apply_filters(data, selection, include_status=True):
    mask = data.contract.isin(selection["contract"])
    for field in RANGES:
        mask &= data[field].between(*selection[field])
    if include_status:
        mask &= data.churned.isin([STATUSES[status] for status in selection["status"]])
    return data.loc[mask]
