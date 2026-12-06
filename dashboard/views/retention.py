import streamlit as st
from dashboard.components import heading


def render(full):
    heading("Customer Retention Strategy", "Four proposed experiments grounded in full-dataset observations.")
    st.caption("Proposed experiments · evidence from the full dataset")
    strategies = [
        ("High", "Support follow-up", full.support_calls.ge(4),
         "Assign a case owner and offer a follow-up after repeated support contact.",
         "Randomize eligible customers to proactive follow-up or usual care. Track repeat contacts and time to resolution."),
        ("High", "Early onboarding", full.tenure_months.le(12) & full.contract.eq("Month-to-month"),
         "Test a guided activation and early check-in for newer month-to-month customers.",
         "Randomize eligible customers to guided or standard onboarding. Track activation and opt-outs."),
        ("Medium", "Plan value review", full.monthly_charges.gt(full.monthly_charges.quantile(.75)),
         "Offer a plan-fit conversation to customers in the highest full-dataset charge band.",
         "Randomize the review invitation versus usual care. Track uptake and complaints."),
        ("Exploratory", "Annual contract offer", full.contract.eq("Month-to-month"),
         "Test an optional annual offer with clear terms.",
         "Randomize offer eligibility versus usual care. Track acceptance, complaints and early cancellations."),
    ]
    targets = ["Customers with four or more recorded support calls",
               "Month-to-month customers in their first 12 months",
               "Customers above the full-dataset 75th charge percentile",
               "Month-to-month customers eligible for an annual offer"]
    guardrails = ["Support workload, repeat contacts and resolution time",
                  "Opt-outs, support queue volume and activation delays",
                  "Plan suitability, complaints and opt-outs",
                  "Complaints, early cancellations and clear consent"]
    for (priority, name, mask, intervention, trial), target, guardrail in zip(strategies, targets, guardrails):
        cohort = full.loc[mask, "churned"]
        with st.container(border=True):
            st.subheader(name)
            if len(cohort) >= 5:
                st.write(f"**{priority} priority** · {cohort.sum():,}/{len(cohort):,} observed churns "
                         f"({cohort.mean():.2%})" + (" · small sample" if len(cohort) < 20 else ""))
            else:
                st.write(f"**{priority} priority** · n={len(cohort)} · rate hidden")
            st.write(f"**Target cohort** · {target}")
            st.write(f"**Intervention** · {intervention}")
            st.write(f"**Experiment** · {trial}")
            st.write("**Primary metric** · Observed churn within the prespecified follow-up window")
            st.write(f"**Guardrails** · {guardrail}")
    st.subheader("Measurement plan")
    st.write("Use churn within a prespecified follow-up window as the primary outcome. Define churn, "
             "baseline, minimum detectable difference, sample size and guardrails before launch. "
             "Analyze customers as randomized and report the absolute rate difference with a confidence interval.")
    st.subheader("Data to collect next")
    st.write("Confirm provenance and the churn definition. Collect timestamped support events, reasons for "
             "contact, service usage, plan changes and experiment assignments. Support friction and price "
             "sensitivity are hypotheses to investigate with those data.")
