# Telecom Customer Churn Analytics & Customer Retention Intelligence

![Python 3.14 tested](https://img.shields.io/badge/Python-3.14%20tested-142840)
[![Streamlit deployment](https://img.shields.io/badge/Streamlit-Live%20Demo-FF4B4B?logo=streamlit&logoColor=white)](https://telecom-churn-analytics-vidur.streamlit.app/)
![24 automated tests passed](https://img.shields.io/badge/pytest-24%20passed-087F78)

**[Live Demo](https://telecom-churn-analytics-vidur.streamlit.app/)**

An interactive business intelligence dashboard that turns 1,000 telecom customer records into a retention case study. It helps an analyst compare observed churn across customer groups, judge the strength and uncertainty of those comparisons, and identify interventions worth testing.

This is the analytics and retention strategy project. The separate **Telecom Customer Churn Prediction** companion project covers predictive modeling.

## Business problem and findings

A retention team needs to decide which customer groups warrant investigation and which interventions to evaluate. The dashboard makes the underlying counts, comparisons, and statistical evidence visible before a team commits to an intervention.

| Full-dataset finding | Evidence | Retention question |
| --- | --- | --- |
| Overall observed churn | 374 of 1,000 customers (37.4%) | Which cohorts account for the largest share of churn? |
| Month-to-month vs. one-year contracts | 284/610 (46.56%) vs. 90/390 (23.08%) | Would an optional annual-plan offer improve retention? |
| Four or more support calls | 109/144 (75.69%) | Would proactive follow-up reduce churn after repeated calls? |
| First-year month-to-month customers | 74/96 (77.08%) | Would guided onboarding improve early retention? |

Churned customers had shorter average tenure and higher average monthly charges. Support calls had the strongest absolute correlation with churn among the numeric features examined (Pearson *r* = 0.406). These are observational associations. The dataset cannot establish causes, intervention lift, or financial impact.

## Dashboard tour

| Page | What to look for |
| --- | --- |
| Executive Overview | Six KPIs, observed churn and contract comparisons, support-call breakdown, and full-dataset benchmarks. |
| Customer Behaviour | Distributions with median lines, outcome comparisons, factor charts, and an ordered relationship explorer. |
| Segmentation & Risk | Tenure × contract and charges × support-call heatmaps, plus an evidence-ranked cohort table. |
| Statistical Intelligence | Hypothesis-test results, adjusted p-values, effect-size intervals, and a filtered correlation heatmap. |
| Retention Strategy | Four proposed experiments with target cohorts, outcomes, and guardrails. |

Global filters cover contract, churn status, tenure, monthly charges, and support calls. The app reports the selected population and warns when filtering on churn status changes the rate denominator. Hypothesis tests use the full dataset. The risk table includes both churn outcomes while applying the other filters.

### Screenshots

See the [screenshot guide](assets/screenshots/README.md) for suggested views. These five captures show the dashboard with the original educational dataset and default filters.

![Executive Overview showing six KPIs, the churn donut, and contract comparison](assets/screenshots/01-executive-overview.png)

<details>
<summary>See the other four dashboard pages</summary>

![Customer Behaviour comparing tenure and monthly charges across churn outcomes](assets/screenshots/02-customer-behaviour.png)

![Segmentation and Risk showing observed cohort churn and sample sizes](assets/screenshots/03-segmentation-risk.png)

![Statistical Intelligence showing hypothesis tests and effect-size intervals](assets/screenshots/04-statistical-intelligence.png)

![Retention Strategy showing proposed experiments and operational guardrails](assets/screenshots/05-retention-strategy.png)

</details>

## Data and analytical methods

The local CSV is an educational dataset provided via Masai as part of the IIT Patna AI/ML course. It contains one row per customer and six fields: customer ID, tenure in months, monthly charges, support-call count, contract type, and binary churn status. The audited file has **1,000 unique IDs, zero duplicate rows, and zero missing values**. The app validates required columns, integer domains, unique IDs, known contract categories, and binary outcome values before rendering. Monthly charges use the source units because the currency is unverified.

**Exploratory analysis.** The notebook and report compare distributions and medians, summarize outcome counts and churn rates by cohort, and calculate Pearson correlations for numeric variables. For binary churn, those Pearson correlations are point-biserial correlations. The notebook, report, and original figures are preserved as local analysis records.

**Segmentation.** Tenure bands are 1–12, 13–24, 25–36, 37–48, 49–60, and 61+ months. Monthly-charge quartile edges are 301, 627, 938.5, 1,233, and 1,499, calculated from the full dataset and held fixed under filtering. Heatmaps label group sizes, flag samples below 20, and hide rate values below five. Segment rates are observed group outcomes and do not estimate individual churn probabilities.

| Comparison | Test | Effect size |
| --- | --- | --- |
| Contract and churn status | Yates-corrected chi-square independence test | Cramér’s V = 0.237, from uncorrected χ² |
| Tenure by churn status | Two-sided Welch t-test | Cohen’s d = −0.839 |
| Monthly charges by churn status | Two-sided Welch t-test | Cohen’s d = 0.606 |
| Support calls by churn status | Two-sided Mann–Whitney U, asymptotic tie correction | Rank-biserial correlation = 0.450 |

All four full-dataset tests remained significant after Bonferroni adjustment (family-wise α = 0.05). Signed effects compare churned with retained customers. Mean differences use Welch–Satterthwaite intervals. Effect sizes use nominal 95% percentile bootstrap intervals with 3,000 replicates and seed 2026. Numeric effects resample within outcome groups. Cramér’s V resamples from the observed joint contract/outcome proportions. These intervals are marginal. Valid interpretation depends on sampling assumptions, including independent customer records, and unknown provenance limits generalization.

**Proposed actions.** Test proactive support follow-up, guided onboarding, a plan-fit conversation for higher-charge customers, and an optional annual offer. Randomize eligible customers against usual care, define a fixed churn outcome window in advance, and monitor workload, complaints, or opt-outs as appropriate.

## Stack and architecture

Python, Streamlit, and Plotly power the dashboard. Pandas, NumPy, and SciPy handle validation, aggregation, and inference. Pytest and Streamlit AppTest cover the analytical and application flows. JupyterLab, Matplotlib, and Seaborn are development dependencies for the original analysis.

```mermaid
flowchart LR
    CSV["Local CSV"] --> V["Schema validation"]
    V --> F["Shared filters"]
    V --> S["Fixed benchmarks and tests"]
    F --> A["Cohort summaries and charts"]
    A --> UI["Five dashboard views"]
    S --> UI
```

```text
app.py                        Streamlit entry point and navigation
dashboard/
  config.py, data.py          Project paths, constants, and schema validation
  filters.py, exports.py      Shared cohort selection and CSV policies
  analytics.py                KPIs and group summaries
  segmentation.py             Fixed bands and small-sample rules
  statistics.py               Inference and uncertainty estimates
  charts.py, styles.py        Plotly theme, chart factories, and UI styling
  components.py, views/       Shared components and five page modules
.streamlit/config.toml        Application configuration
assets/screenshots/           Capture checklist and future image slots
tests/                        Regression suite and source hash manifest
requirements.txt              Runtime dependencies
requirements-dev.txt          Test and notebook dependencies
data/, notebooks/, reports/   Local-only source and analysis artifacts
```

## Run locally

From the project root, use Python 3.14 to match the verified environment. The authorized course CSV is included at `data/customers.csv`.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

On macOS or Linux, use `./.venv/bin/python` in place of the Windows interpreter path. Open [localhost:8501](http://127.0.0.1:8501). The public app offers aggregate CSV export only. The course CSV is available separately in the GitHub repository.

### Testing

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -q
```

The clean Windows environment resolved Streamlit 1.68.0, Plotly 7.2.0, Pandas 3.1.2, NumPy 2.5.5, SciPy 1.18.1, and pytest 9.2.0. **24 tests passed**. Coverage includes navigation across all five pages, filters and reset, source hash verification, data validation, EDA reference values, statistics, chart labels and ordering, sample-size suppression, and export controls. The complete suite requires the original local artifacts listed in `tests/original-sha256.txt`.

## Provenance and acknowledgements

The educational dataset was provided via Masai as part of the IIT Patna AI/ML course. Thank you to the course team for providing the dataset. The project author received confirmation from Masai that public sharing of the course dataset and project is permitted. The original creator and owner are unverified, and this project does not assert a dataset license. The source does not establish whether the records are synthetic or represent a real telecom company.

The [EDA notebook](notebooks/data_analysis_telecom_churn_prediction.ipynb), [analytical report](reports/eda_report.md), and [original figures](reports/figures/) preserve the earlier analysis. Any statement in those archives about unverified redistribution permission predates the author’s confirmation from Masai.

## Streamlit Community Cloud

Use branch `main`, entry point `app.py`, and select **Python 3.14** in Advanced settings to match the tested interpreter. The root `requirements.txt` supplies runtime dependencies. The application uses repository-relative paths and needs no secrets. The public dashboard only exposes aggregate CSV exports.

See the [Community Cloud deployment guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy).

Future work includes documenting the observation window and churn definition, validating findings on a later cohort, adding timestamped service signals, and measuring retention experiments with prespecified outcomes.

## Portfolio copy

**GitHub description**

Interactive business intelligence dashboard for telecom customer churn, featuring exploratory data analysis, statistical inference, customer segmentation and evidence-based retention strategies.

**GitHub topics**

`customer-churn`, `streamlit`, `plotly`, `business-intelligence`, `customer-segmentation`, `statistical-analysis`, `customer-retention`, `python`

**LinkedIn Featured summary**

I built a five-page Streamlit dashboard to investigate telecom churn across 1,000 customer records. It combines interactive cohort analysis, hypothesis tests with effect-size intervals, and a retention experiment plan. The project demonstrates how to turn exploratory analysis into a decision tool while making sample size, uncertainty, and data provenance visible.
