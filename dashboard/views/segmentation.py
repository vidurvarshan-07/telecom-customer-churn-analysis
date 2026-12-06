import streamlit as st

from dashboard.charts import heatmap
from dashboard.components import has_rows, heading, show
from dashboard.config import SMALL_N
from dashboard.segmentation import segment, segment_summary


def render(selected, risk_population, edges, calls):
    heading("Customer Segmentation & Risk", "Compare observed churn across explainable customer groups.")
    st.caption("Observed group churn rates. Tenure bands are in months. Charge bands use full-dataset "
               "quartiles and source units. Brackets indicate inclusive endpoints.")
    st.caption("* Small sample (5–19) · Rate hidden (1–4) · Empty (0). Cohort rates describe observed outcomes.")
    definitions = {"Tenure and contract": ("Tenure band", "contract"),
                   "Support calls and charges": ("support_calls", "Charge band")}
    if has_rows(selected):
        grouped = segment(selected, edges, calls)
        for name, (y, x) in definitions.items():
            show(heatmap(segment_summary(grouped, [y, x]), y, x, name))
        st.caption("Compare rates within each heatmap using the displayed customer counts.")
    st.subheader("Risk-priority table")
    st.caption(f"Both churn outcomes included · {len(risk_population):,} customers. "
               "Ranks observed rates for groups with at least 20 customers.")
    if not has_rows(risk_population):
        return
    family = st.selectbox("Segment definition", list(definitions))
    fields = list(definitions[family])
    table = segment_summary(segment(risk_population, edges, calls), fields)
    table["Rank"] = table.rate.where(table.customers.ge(SMALL_N)).rank(ascending=False, method="min")
    table = table.sort_values(["Rank", "customers"], ascending=[True, False])
    table = table.rename(columns={"rate": "Observed churn", "customers": "Customers",
                                  "churned": "Churned customers", "contract": "Contract type",
                                  "support_calls": "Support calls"})
    st.dataframe(table, hide_index=True, column_config={
        "Observed churn": st.column_config.ProgressColumn(format="percent", min_value=0, max_value=1),
        "Rank": st.column_config.NumberColumn(format="%.0f"),
    })
