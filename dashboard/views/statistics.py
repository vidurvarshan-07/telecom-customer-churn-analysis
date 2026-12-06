import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import streamlit as st

from dashboard.components import heading, show
from dashboard.config import FEATURES, TEAL
from dashboard.charts import style
from dashboard.statistics import full_tests, RESAMPLES, SEED

cached_tests = st.cache_data(show_spinner="Computing full-dataset statistical intervals…")(full_tests)


def render(selected, full):
    heading("Statistical Intelligence", "Evidence, effect magnitude and uncertainty across four exploratory tests.")
    st.subheader(f"Full dataset · {len(full):,} customers")
    st.caption("Fixed exploratory hypothesis tests · family-wise α = 0.05")
    tests = cached_tests(full)
    if not tests:
        st.info("The dataset has insufficient outcome or contract variation for these tests.")
    else:
        st.dataframe(pd.DataFrame([{
            "Test": t["test"], "Statistic": f"{t['statistic']:,.3f}", "Raw p": f"{t['p']:.3g}",
            "Adjusted p": f"{t['adjusted_p']:.3g}",
            "Decision": "Significant" if t["adjusted_p"] <= .05 else "Not significant",
            "Effect": f"{t['effect_name']} · {t['effect']:.3f}",
        } for t in tests]), hide_index=True)
        st.subheader("Effect estimates and uncertainty")
        st.caption("Nominal 95% intervals for individual estimates. Simultaneous coverage is not implied. "
                   "Bonferroni adjustment applies to the p-values.")
        measures = list(dict.fromkeys(t["effect_name"] for t in tests))
        for column, measure in zip(st.columns(len(measures)), measures):
            rows = [t for t in tests if t["effect_name"] == measure]
            with column:
                show(interval_figure(measure, rows))
                st.caption({
                    "Cohen’s d": "Churned customers had shorter tenure and higher monthly charges on average.",
                    "Rank-biserial correlation": "Support-call counts tended to rank higher among churned customers.",
                }.get(measure, "Contract type and observed churn were associated in this dataset."))
    for test in tests:
        with st.expander(f"Hypotheses and details · {test['test']}"):
            st.write(f"**H₀** {test['null']}  \n**H₁** {test['alternative']}")
            st.write(f"Statistic **{test['statistic']:,.3f}** · raw p **{test['p']:.3g}** · "
                     f"Bonferroni-adjusted p **{test['adjusted_p']:.3g}**")
            decision = "Reject H₀" if test["adjusted_p"] <= .05 else "Fail to reject H₀"
            lo, hi = test["effect_ci"]
            st.write(f"{decision} · **{test['effect_name']} {test['effect']:.3f}** "
                     f"(95% CI {lo:.3f} to {hi:.3f})")
            if test["difference_ci"]:
                lo, hi = test["difference_ci"]
                st.write(f"Mean difference, churned minus retained · **{test['difference']:.2f}** "
                         f"(95% CI {lo:.2f} to {hi:.2f})")
    with st.expander("Methodology and interpretation"):
        st.markdown(f"""
**Mean differences.** Welch–Satterthwaite t intervals use group-specific variances.
Welch permits unequal variances and relies on approximate normality of the sample means.
Numeric effects and test statistics use churned minus retained ordering.

**Effect sizes.** The 95% percentile bootstrap uses {RESAMPLES:,} replicates with seed {SEED}.
Cohen’s d uses a pooled standard deviation. It and rank-biserial correlation resample
independently within each churn group, preserving group sizes. Cramér’s V resamples
paired contract/outcome counts via a multinomial draw from observed joint proportions.
Intervals are marginal, conditional on the observed sample and its sampling assumptions.

**Assumptions.** Tests assume independent customers. Chi-square needs adequate expected
counts. Mann–Whitney uses an asymptotic tie correction and assesses differences in ranks
and distributions. A median-shift interpretation would require comparable distribution shapes.
Unknown sampling and observation windows limit generalization.

**Business relevance.** Adjusted p-values describe evidence against the null hypotheses.
Effect sizes describe magnitude. Business value requires intervention outcomes, costs and
operational context. These observational comparisons cannot establish causation.
""")
    st.subheader(f"Filtered descriptive correlations · {len(selected):,} customers")
    if len(selected) < 2:
        st.info("Select at least two customers to explore correlations.")
        return
    corr = selected[list(FEATURES)].rename(columns=FEATURES).corr()
    show(style(px.imshow(corr, text_auto=".2f", zmin=-1, zmax=1, color_continuous_scale="RdBu_r",
                         aspect="auto", labels={"color": "Pearson r"})))
    st.caption("Positive values indicate variables rise together. Negative values indicate an inverse relationship. "
               "Blank cells indicate undefined correlations, such as a constant churn outcome. "
               "With binary churn, Pearson r is the point-biserial correlation.")


def interval_figure(measure, rows):
    fig = go.Figure()
    for row in rows:
        lo, hi = row["effect_ci"]
        label = row["test"].split(" · ")[-1].capitalize()
        if "chi-square" in row["test"]:
            label = "Contract"
        fig.add_scatter(x=[lo, hi], y=[label, label], mode="lines+markers",
                        line=dict(color=TEAL, width=3),
                        marker=dict(symbol="line-ns-open", color=TEAL, size=11, line_width=2),
                        hovertemplate=f"95% CI {lo:.3f} to {hi:.3f}<extra></extra>")
        fig.add_scatter(x=[row["effect"]], y=[label], mode="markers",
                        marker=dict(color=TEAL, size=11, line=dict(color="white", width=1.5)),
                        hovertemplate="Estimate %{x:.3f}<extra></extra>")
    fig.add_vline(x=0, line_dash="dot", line_color="#64778A")
    return (style(fig).update_layout(title=measure, height=245, showlegend=False)
            .update_yaxes(showgrid=False))
