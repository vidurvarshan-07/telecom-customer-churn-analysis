# Telecom Customer Churn: Exploratory Data Analysis Report

## Executive summary

This analysis covers 1,000 telecom customers. Of these, 374 customers churned and 626 were retained, giving an overall churn rate of 37.4%.

The strongest numerical relationship with churn was the number of support calls (`r = 0.406`). Tenure had a negative relationship with churn (`r = -0.376`), while monthly charges had a positive relationship (`r = 0.282`). Contract type was also important: month-to-month customers had a 46.56% churn rate, compared with 23.08% for customers on one-year contracts.

These results identify associations and higher-risk customer groups. They do not show that any feature directly causes churn.

## Data quality and scope

- Dataset: `data/customers.csv`
- Shape: 1,000 rows and 6 columns
- Missing values: 0
- Duplicate rows: 0
- Customer ID range: 1 to 1,000
- Contract types: 610 month-to-month and 390 one-year customers
- Numerical feature ranges:
  - Tenure: 1 to 71 months; mean 35.489; median 35
  - Monthly charges: 301 to 1,499; mean 919.419; median 938.5
  - Support calls: 0 to 7; mean 2.028; median 2

The dataset is complete for the variables used in the notebook. The customer identifier is not treated as an explanatory feature.

The original source, collection method, and redistribution terms are unverified. The dataset's representativeness and suitability for operational use are unknown.

See the [numeric feature distributions](figures/numeric_feature_distributions.png) and [contract distribution](figures/contract_distribution.png) for the full sample.

## Churn profile

![Customer churn distribution](figures/churn_distribution.png)

The class distribution is moderately imbalanced: 62.6% of customers were retained and 37.4% churned. This should be considered when evaluating later predictive models; accuracy alone would not fully describe model performance.

## Main findings

### Contract type

![Churn rate by contract type](figures/churn_rate_by_contract.png)

| Contract | Customers | Churned | Churn rate |
| --- | ---: | ---: | ---: |
| Month-to-month | 610 | 284 | 46.56% |
| One year | 390 | 90 | 23.08% |

Month-to-month customers had approximately twice the observed churn rate of one-year customers. The notebook's continuity-corrected chi-square test found a statistically significant association between contract type and churn (`chi-square = 55.024`, `p = 1.19e-13`). The uncorrected statistic used for the effect-size calculation gave Cramer's V of `0.237`.

### Customer tenure

![Customer tenure versus churn](figures/tenure_vs_churn.png)

Retained customers had an average tenure of 41.510 months, compared with 25.412 months for churned customers. Tenure was negatively correlated with churn (`r = -0.376`). The statistical comparison was significant, and the standardized mean difference was large in magnitude (`Cohen's d = -0.839`).

### Monthly charges

![Monthly charges versus churn](figures/monthly_charges_vs_churn.png)

Churned customers paid an average of 1,047.826 per month, compared with 842.703 for retained customers. Monthly charges were positively correlated with churn (`r = 0.282`). The group difference was statistically significant and had a moderate standardized effect (`Cohen's d = 0.606`).

### Support calls

![Churn rate by number of support calls](figures/churn_rate_by_support_calls.png)

Support calls had the strongest numerical correlation with churn (`r = 0.406`). Retained customers averaged 1.591 calls, while churned customers averaged 2.759 calls.

| Support calls | Customers | Churn rate |
| ---: | ---: | ---: |
| 0 | 135 | 10.37% |
| 1 | 251 | 24.70% |
| 2 | 280 | 35.00% |
| 3 | 190 | 47.89% |
| 4 | 88 | 67.05% |
| 5 | 42 | 85.71% |
| 6 | 13 | 100.00% |
| 7 | 1 | 100.00% |

Across customers with four or more calls, 109 of 144 churned (75.69%). The notebook's Mann-Whitney comparison was statistically significant (`U = 64,425`, `p = 2.88e-34`), with a rank-biserial correlation of `0.450` when the churned group was used first for the effect-size calculation. Rates for six and seven calls should be interpreted carefully because those groups contain only 13 and 1 customer, respectively.

## Combined customer segments

![Churn rate by tenure and contract](figures/churn_rate_by_tenure_and_contract.png)

The highest-risk tenure/contract segment was month-to-month customers with 1-12 months of tenure, with a churn rate of 77.08%. The lowest observed rate was 4.00% among one-year customers with more than 60 months of tenure.

Churn generally decreased as tenure increased for both contract groups, while month-to-month customers had higher rates in every tenure band.

![Churn rate by support calls and monthly charges](figures/churn_rate_by_support_calls_and_charges.png)

The support-call and charge heatmap provides a more detailed view of combined risk patterns. Small cells can produce unstable percentages, so these values are most useful for exploration rather than firm operational thresholds.

## Correlation overview

![Feature correlation heatmap](figures/feature_correlation_heatmap.png)

| Feature | Pearson correlation with churn |
| --- | ---: |
| Support calls | 0.406 |
| Tenure months | -0.376 |
| Monthly charges | 0.282 |

No single feature fully explains churn. The observed relationships support using several features together in predictive analysis.

## Practical implications

- Customers with repeated support contact form a clear high-risk group in this dataset.
- Newer month-to-month customers may be useful candidates for proactive onboarding and retention programs.
- Higher-charge customers may benefit from plan reviews or clearer value communication.
- One-year offers could be tested as a retention strategy, but this observational analysis does not establish that changing a contract will prevent churn.

## Limitations

- The dataset contains 1,000 customers and a limited set of customer attributes.
- The analysis is observational and cannot establish causation.
- Very small subgroups, especially customers with six or seven support calls, have unstable churn-rate estimates.
- The data does not include customer demographics, payment history, service usage, complaint details, competitor activity, or time-based behavior.
- Statistical significance does not by itself imply business importance.
- Findings describe this dataset and should be validated on new or later customer data before operational use.

## Reproducibility

The executed notebook is stored at `notebooks/data_analysis_telecom_churn_prediction.ipynb`. It reads the unchanged `data/customers.csv` file and exports all 10 figures to `reports/figures/` at 300 DPI. All 42 code cells completed without errors during verification.
