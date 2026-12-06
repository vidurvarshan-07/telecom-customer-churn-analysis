import ipaddress

import pandas as pd

from dashboard.analytics import kpis
from dashboard.config import MIN_DISPLAY_N
from dashboard.segmentation import segment, segment_summary


def local_download_allowed(opt_in, address):
    try:
        return opt_in == "1" and ipaddress.ip_address(address).is_loopback
    except ValueError:
        return False


def customer_csv(selected):
    return selected.drop(columns="customer_id").to_csv(index=False)


def summary_csv(selected, edges, calls):
    fields = ["Tenure band", "contract"]
    summary = segment_summary(segment(selected, edges, calls), fields)
    summary["Scope"] = "Tenure by contract"
    metrics = kpis(selected)
    if len(selected) < MIN_DISPLAY_N:
        metrics = {"customers": len(selected)}
    overall = pd.DataFrame([{**metrics, "Scope": "Overall selection"}])
    return pd.concat([overall, summary], ignore_index=True).rename(columns={
        "contract": "Contract type", "customers": "Customers", "churned": "Churned customers",
        "retained": "Retained customers", "rate": "Observed churn (fraction)",
        "tenure": "Average tenure (months)", "charges": "Average monthly charges",
    }).to_csv(index=False)
