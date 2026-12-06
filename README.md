# Telecom Customer Churn Analytics & Customer Retention Intelligence

![Python 3.14 tested](https://img.shields.io/badge/Python-3.14%20tested-142840)
![Streamlit dashboard](https://img.shields.io/badge/Streamlit-Interactive%20BI-087F78)
![Source-only tests](https://img.shields.io/badge/pytest-Source--only%20tests-087F78)

An interactive business intelligence dashboard for exploring customer churn and retention strategy. It helps an analyst compare observed churn across customer groups, judge the strength and uncertainty of those comparisons, and identify interventions worth testing.

This is the analytics and retention strategy project. The separate **Telecom Customer Churn Prediction** companion project covers predictive modeling.

## Business problem

The dashboard helps retention teams compare observed churn across customer cohorts, assess statistical uncertainty, and choose interventions to test.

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

See the [screenshot guide](assets/screenshots/README.md) for suggested views. Dashboard captures containing course-derived findings require disclosure review before they are included in a public release.


## Data and analytical methods

The local CSV is an educational dataset provided through the IIT Patna AI/ML course. It contains one row per customer and six fields: customer ID, tenure in months, monthly charges, support-call count, contract type, and binary churn status. The app validates required columns, integer domains, unique IDs, known contract categories, and binary outcome values before rendering. Monthly charges use the source units because the currency is unverified.

**Exploratory analysis.** The notebook and report compare distributions and medians, summarize outcome counts and churn rates by cohort, and calculate Pearson correlations for numeric variables. For binary churn, those Pearson correlations are point-biserial correlations. The notebook, report, and original figures are preserved as local analysis records.

**Segmentation.** Tenure bands are 1–12, 13–24, 25–36, 37–48, 49–60, and 61+ months. Monthly-charge quartile edges are computed from the supplied full dataset and held fixed under filtering. Heatmaps label group sizes, flag samples below 20, and hide rate values below five. Segment rates are observed group outcomes and do not estimate individual churn probabilities.

| Comparison | Test | Effect size |
| --- | --- | --- |
| Contract and churn status | Yates-corrected chi-square independence test | Cramér’s V |
| Tenure by churn status | Two-sided Welch t-test | Cohen’s d |
| Monthly charges by churn status | Two-sided Welch t-test | Cohen’s d |
| Support calls by churn status | Two-sided Mann–Whitney U, asymptotic tie correction | Rank-biserial correlation |

The dashboard applies Bonferroni adjustment across the full-dataset tests (family-wise α = 0.05). Signed effects compare churned with retained customers. Mean differences use Welch–Satterthwaite intervals. Effect sizes use nominal 95% percentile bootstrap intervals with 3,000 replicates and seed 2026. Numeric effects resample within outcome groups. Cramér’s V resamples from the observed joint contract/outcome proportions. These intervals are marginal. Valid interpretation depends on sampling assumptions, including independent customer records, and unknown provenance limits generalization.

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
tests/                        Artifact-independent test suite
requirements.txt              Runtime dependencies
requirements-dev.txt          Test and notebook dependencies
data/, notebooks/, reports/   Local-only source and analysis artifacts
```

## Run locally

From the project root, use Python 3.14 to match the verified environment. Place a CSV you are authorized to use at `data/customers.csv`. The CSV is excluded from this release. Use an authorized dataset matching the six-column schema in `dashboard/data.py`.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

On macOS or Linux, use `./.venv/bin/python` in place of the Windows interpreter path. Open [localhost:8501](http://127.0.0.1:8501). Customer-level CSV export requires explicit local opt-in and a loopback listener. Leave that opt-in unset for shared environments.

### Testing

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -q
```

The source-only suite covers the local export gate and bootstrap handling of ties using hand-constructed inputs. The private regression suite and original-artifact hashes remain in the local project.

## Provenance, publication, and next steps

The dataset was provided through the IIT Patna AI/ML course for educational use. Its original creator and owner are unverified, and the available provenance does not establish whether the records are synthetic or represent a real telecom company. The sampling design, collection period, churn definition, and currency are also unverified. **Public redistribution permission has not been confirmed.** The original CSV, notebook and its outputs, and report artifacts remain excluded from the source-only repository scope. Removing customer IDs does not grant redistribution rights. Small-cohort suppression reduces direct disclosure in specific outputs. It does not establish anonymity under repeated queries or overlapping filters.

For a source-only portfolio release, review the exact file list and publish the app code, dependency files, and disclosure-reviewed documentation. Review aggregate findings, figures, and screenshots individually before including them. For a public interactive demo, obtain permission for the current dataset or select an explicitly licensed replacement, then validate its schema, disclosure risks, analytical references, and test fixtures. Keep customer-level exports disabled on the public instance.

The entry point, dependency manifest, and configuration follow the [Streamlit Community Cloud file layout](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/file-organization). Community Cloud needs an approved data source at runtime. Select a supported Python version and validate the app in its Linux environment before sharing a public URL. See the [platform configuration and environment notes](https://docs.streamlit.io/deploy/streamlit-community-cloud/status).

Future work includes documenting the observation window and churn definition, validating findings on a later cohort, adding timestamped service signals, and measuring retention experiments with prespecified outcomes.

## Portfolio copy

**GitHub description**

Interactive business intelligence dashboard for telecom customer churn, featuring exploratory data analysis, statistical inference, customer segmentation and evidence-based retention strategies.

**GitHub topics**

`customer-churn`, `streamlit`, `plotly`, `business-intelligence`, `customer-segmentation`, `statistical-analysis`, `customer-retention`, `python`

**LinkedIn Featured summary**

I built a five-page Streamlit dashboard to investigate telecom churn across customer cohorts. It combines interactive cohort analysis, hypothesis tests with effect-size intervals, and a retention experiment plan. The project demonstrates how to turn exploratory analysis into a decision tool while making sample size, uncertainty, and data provenance visible.
