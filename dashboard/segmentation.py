import numpy as np
import pandas as pd

from dashboard.analytics import summarize
from dashboard.config import CONTRACTS, SMALL_N, MIN_DISPLAY_N

TENURE_LABELS = ["1–12", "13–24", "25–36", "37–48", "49–60", "61+ months"]


def charge_edges(data):
    return data.monthly_charges.quantile([0, .25, .5, .75, 1]).to_numpy()


def segment(data, edges, calls):
    result = data.copy()
    result["contract"] = pd.Categorical(result.contract, categories=CONTRACTS)
    result["support_calls"] = pd.Categorical(result.support_calls, categories=calls, ordered=True)
    result["Tenure band"] = pd.cut(result.tenure_months, [0, 12, 24, 36, 48, 60, np.inf],
                                   labels=TENURE_LABELS)
    unique = np.unique(edges)
    if len(unique) == 1:
        result["Charge band"] = pd.Categorical([f"{unique[0]:g}"] * len(result),
                                               categories=[f"{unique[0]:g}"])
    else:
        labels = [f"{'[' if i == 0 else '('}{a:g}, {b:g}]" for i, (a, b) in
                  enumerate(zip(unique[:-1], unique[1:]))]
        result["Charge band"] = pd.cut(result.monthly_charges, unique, labels=labels, include_lowest=True)
    return result


def segment_summary(data, fields):
    result = summarize(data, fields)
    result["Sample"] = np.select(
        [result.customers.eq(0), result.customers.lt(MIN_DISPLAY_N), result.customers.lt(SMALL_N)],
        ["Empty", "Rate hidden", "Small sample"], default="20 or more")
    result.loc[result.customers.lt(MIN_DISPLAY_N), ["rate", "churned"]] = np.nan
    return result
