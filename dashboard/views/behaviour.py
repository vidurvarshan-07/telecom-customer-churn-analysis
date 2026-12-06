import streamlit as st

from dashboard.analytics import summarize
from dashboard.charts import comparison, distribution, relationship, rates
from dashboard.components import has_rows, show, heading
from dashboard.config import FEATURES


def render(selected):
    heading("Customer Behaviour", "Explore how customer characteristics vary across observed outcomes.")
    if not has_rows(selected):
        return
    fields = list(FEATURES)[:3]
    data = selected.assign(Status=selected.churned.map({0: "Retained", 1: "Churned"}))
    distributions, comparison_tab, factors, explorer = st.tabs(
        ["Distributions", "Outcome comparisons", "Churn-associated factors", "Relationship explorer"])
    with distributions:
        distribution_charts(data, fields)
    with comparison_tab:
        for column, field in zip(st.columns(2), fields[:2]):
            with column:
                show(comparison(data, field))
                medians = data.groupby("Status")[field].median()
                st.caption("Median · " + " · ".join(f"{status}: {value:,.1f}"
                                                   for status, value in medians.items()))
        st.caption("Boxes span the first and third quartiles. The line marks the median. "
                   "Whiskers are explicitly set to the observed minimum and maximum.")
        stats = data.groupby("Status")[fields].agg(["count", "mean", "median", "std"]).round(2)
        labels = {"count": "Customers", "mean": "Mean", "median": "Median", "std": "Std. deviation"}
        stats.columns = [f"{FEATURES[field]} · {labels[stat]}" for field, stat in stats.columns]
        st.dataframe(stats)
    with factors:
        for column, field, title in zip(st.columns(2), ["support_calls", "contract"],
                                        ["Churn by support calls", "Churn by contract"]):
            with column:
                show(rates(summarize(data, [field]), field, title))
        st.caption("Striped bars mark samples of 5–19 customers. Rates for fewer than five are hidden. "
                   "Compare rates alongside denominators when choosing cohorts for further study.")
    with explorer:
        x = st.selectbox("Horizontal axis", fields, format_func=FEATURES.get)
        y = st.selectbox("Vertical axis", [field for field in fields if field != x], format_func=FEATURES.get)
        show(relationship(data, x, y))
        st.caption("The panels share ordered bins and a common count scale. Each cell shows the frequency "
                   "for one outcome, so groups remain visible even when they occupy the same ranges.")


def distribution_charts(data, fields):
    for column, field in zip(st.columns(3), fields):
        with column:
            values = data[field]
            show(distribution(values, field))
            low, high = values.quantile([.25, .75])
            st.caption(f"Dotted line: median {values.median():,.1f}. "
                       f"Middle 50%: {low:,.1f}–{high:,.1f}.")
