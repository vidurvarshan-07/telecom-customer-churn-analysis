import streamlit as st

from dashboard.analytics import kpis, summarize
from dashboard.charts import donut, rates
from dashboard.components import has_rows, heading, show
from dashboard.config import SMALL_N


def render(selected, *, full):
    """Render the selected cohort alongside fixed evidence from the full dataset."""
    heading("Telecom Retention Intelligence",
            "Executive Overview · Customer churn, service contact and retention priorities", executive=True)
    if not has_rows(selected):
        return
    m = kpis(selected)
    for metrics in [
        [("Customers", f"{m['customers']:,}"), ("Observed churn", f"{m['rate']:.1%}"),
         ("Churned", f"{m['churned']:,}")],
        [("Retained", f"{m['retained']:,}"), ("Average tenure", f"{m['tenure']:.1f} months"),
         ("Average monthly charges", f"{m['charges']:,.2f}")],
    ]:
        for column, (label, value) in zip(st.columns(3), metrics):
            with column:
                with st.container(key=f"{'churn_metrics' if label in ('Observed churn', 'Churned') else 'metric'}_{label.replace(' ', '_')}"):
                    st.metric(label, value, border=True)
    contract = summarize(selected, ["contract"])
    benchmark = full.churned.mean()
    left, right = st.columns([1, 1.4])
    with left:
        show(donut(m["retained"], m["churned"]))
        st.caption(f"{m['churned']:,} of {m['customers']:,} selected customers churned.")
    with right:
        show(rates(contract, "contract", "Observed churn by contract", benchmark=benchmark))
        if len(contract) == 2 and contract.customers.ge(SMALL_N).all():
            gap = (contract.rate.max() - contract.rate.min()) * 100
            st.caption(f"Selected contract rates differ by {gap:.2f} percentage points.")
    show(rates(summarize(selected, ["support_calls"]), "support_calls",
               "Observed churn by support-call count", benchmark=benchmark))
    repeated = selected.loc[selected.support_calls.ge(4), "churned"]
    if len(repeated) >= SMALL_N:
        st.caption(f"{repeated.sum():,} of {len(repeated):,} selected customers with four or more calls "
                   f"churned ({repeated.mean():.2%}).")
    st.caption(f"Dotted line: full-dataset churn ({benchmark:.1%}). Striped bars mark samples of 5–19. "
               "Rates below five customers are hidden.")
    st.subheader("Full-dataset findings and priority cohorts")
    st.write(f"**{full.churned.mean():.1%} overall observed churn** · " + " · ".join(
        f"{row['contract']}: {row['rate']:.2%} (n={row['customers']})"
        for _, row in summarize(full, ["contract"]).iterrows()))
    high_calls = full.loc[full.support_calls.ge(4), "churned"]
    early = full.loc[full.tenure_months.le(12) & full.contract.eq("Month-to-month"), "churned"]
    for label, cohort in [("Four or more support calls", high_calls),
                          ("Month-to-month, first 12 months", early)]:
        detail = (f"{cohort.sum():,} of {len(cohort):,} churned ({cohort.mean():.2%})"
                  if len(cohort) >= 5 else f"n={len(cohort)} · rate hidden")
        st.write(f"**{label}** · {detail}" + (" · small sample" if 5 <= len(cohort) < 20 else ""))
    st.caption("Charges are shown in source units. These indicators describe observed outcomes.")
