import os

import streamlit as st

from dashboard.components import population, sidebar
from dashboard.config import DATA_PATH
from dashboard.data import load_data
from dashboard.filters import apply_filters
from dashboard.exports import customer_csv, local_download_allowed, summary_csv
from dashboard.segmentation import charge_edges
from dashboard.styles import CSS
from dashboard.views import behaviour, executive, retention, segmentation, statistics

st.set_page_config(page_title="Telecom Retention Intelligence", page_icon="📊", layout="wide")


@st.cache_data(show_spinner="Loading customer records…")
def cached_load(path, modified_at):
    return load_data(path)


def main():
    try:
        full = cached_load(DATA_PATH, DATA_PATH.stat().st_mtime_ns)
    except (OSError, ValueError) as exc:
        st.error(f"Customer data could not be loaded. Check data/customers.csv and its schema. {exc}")
        return
    st.markdown(CSS, unsafe_allow_html=True)
    with st.sidebar:
        st.markdown("### Retention Intelligence")

    def overview():
        executive.render(selected, full=full)

    pages = [
        st.Page(overview, title="Executive Overview", icon=":material/dashboard:", default=True),
        st.Page(lambda: behaviour.render(selected), title="Customer Behaviour",
                url_path="behaviour", icon=":material/groups:"),
        st.Page(lambda: segmentation.render(selected, risk, edges, calls), title="Segmentation & Risk",
                url_path="segmentation", icon=":material/grid_view:"),
        st.Page(lambda: statistics.render(selected, full), title="Statistical Intelligence",
                url_path="statistics", icon=":material/analytics:"),
        st.Page(lambda: retention.render(full), title="Retention Strategy",
                url_path="retention", icon=":material/assignment:"),
    ]
    page = st.navigation(pages)
    selection, baseline = sidebar(full)
    selected = apply_filters(full, selection)
    risk = apply_filters(full, selection, include_status=False)
    edges = charge_edges(full)
    calls = sorted(full.support_calls.unique())
    population(selected, full, selection, baseline)
    page.run()
    with st.sidebar.expander("Download selection"):
        st.caption("Customer records are restricted to local use. Redistribution rights are unverified.")
        if local_download_allowed(os.getenv("CHURN_LOCAL_CUSTOMER_EXPORT"), st.get_option("server.address")):
            st.download_button("Filtered customer CSV", customer_csv(selected),
                               "filtered_customers.csv", "text/csv", disabled=selected.empty)
        st.download_button("Aggregated summary CSV", summary_csv(selected, edges, calls),
                           "churn_summary.csv", "text/csv", disabled=selected.empty,
                           on_click="ignore")


main()
