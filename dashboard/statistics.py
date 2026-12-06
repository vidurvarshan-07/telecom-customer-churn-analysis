import numpy as np
import pandas as pd
from scipy import stats

SEED = 2026
RESAMPLES = 3000


def _d(a, b):
    pooled = np.sqrt(((len(a)-1)*a.var(ddof=1) + (len(b)-1)*b.var(ddof=1)) / (len(a)+len(b)-2))
    return (a.mean()-b.mean()) / pooled if pooled else np.nan


def _rank(a, b):
    return 2 * stats.mannwhitneyu(a, b, method="asymptotic").statistic / (len(a)*len(b)) - 1


def _v(table):
    columns, rows = table.sum(axis=0), table.sum(axis=1)
    if (columns == 0).any() or (rows == 0).any():
        return np.nan
    # This routine receives only 2 × 2 tables, where min(rows, columns) - 1 = 1.
    total = table.sum()
    expected = np.outer(rows, columns) / total
    return np.sqrt(np.sum((table - expected)**2 / expected) / total)


def _rank_bootstrap(a, b, rng):
    # Count concordant pairs and half-weight ties directly on the discrete call counts.
    # Integer codes support sparse or nonconsecutive call values.
    values = np.union1d(a, b)
    a, b = np.searchsorted(values, a), np.searchsorted(values, b)
    effects = []
    for _ in range(RESAMPLES):
        first = np.bincount(rng.choice(a, len(a)), minlength=len(values))
        second = np.bincount(rng.choice(b, len(b)), minlength=len(values))
        wins = first @ (second.cumsum() - .5 * second)
        effects.append(2 * wins / (len(a) * len(b)) - 1)
    return effects


def full_tests(data):
    retained, churned = (data.loc[data.churned.eq(status)] for status in (0, 1))
    table = pd.crosstab(data.contract, data.churned).to_numpy()
    rng = np.random.default_rng(SEED)
    results = []

    def interval(values):
        return tuple(np.nanquantile(values, [.025, .975]))

    def bootstrap(a, b, effect):
        return interval([effect(rng.choice(a, len(a)), rng.choice(b, len(b))) for _ in range(RESAMPLES)])

    def add(test, null, alternative, result, name, effect, ci, difference=np.nan, diff_ci=None):
        results.append(dict(test=test, null=null, alternative=alternative, statistic=result.statistic,
                            p=result.pvalue, effect_name=name, effect=effect, effect_ci=ci,
                            difference=difference, difference_ci=diff_ci))

    if table.shape == (2, 2):
        counts = rng.multinomial(table.sum(), table.ravel()/table.sum(), size=RESAMPLES)
        add("Yates-corrected chi-square", "Contract and churn status are independent.",
            "Contract and churn status are associated.", stats.chi2_contingency(table),
            "Cramér’s V (uncorrected χ²)", _v(table), interval([_v(c.reshape(2, 2)) for c in counts]))
    if min(len(retained), len(churned)) >= 2:
        for field, label in [("tenure_months", "tenure"), ("monthly_charges", "monthly charges")]:
            a, b = churned[field].to_numpy(), retained[field].to_numpy()
            result = stats.ttest_ind(a, b, equal_var=False)
            add(f"Welch t-test · {label}", f"The two churn groups have equal mean {label}.",
                f"The two churn groups have different mean {label}.", result, "Cohen’s d",
                _d(a, b), bootstrap(a, b, _d), a.mean()-b.mean(), tuple(result.confidence_interval()))
        a, b = churned.support_calls.to_numpy(), retained.support_calls.to_numpy()
        add("Mann–Whitney U · support calls", "The groups have the same support-call distribution.",
            "The groups have different support-call distributions.",
            stats.mannwhitneyu(a, b, alternative="two-sided", method="asymptotic"),
            "Rank-biserial correlation", _rank(a, b), interval(_rank_bootstrap(a, b, rng)))
    for row in results:
        row["adjusted_p"] = min(1., row["p"] * len(results))
    return results
