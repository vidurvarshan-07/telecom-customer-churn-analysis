from hashlib import sha256
from io import StringIO

import numpy as np
import pandas as pd
import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest
from streamlit.navigation.page import calc_hash

from dashboard.analytics import kpis, summarize
from dashboard.charts import comparison, distribution, donut, heatmap, rates, relationship
from dashboard.config import ROOT
from dashboard.data import load_data
from dashboard.exports import customer_csv, local_download_allowed, summary_csv
from dashboard.filters import apply_filters, defaults
from dashboard.segmentation import charge_edges, segment, segment_summary
from dashboard.statistics import _rank, _rank_bootstrap, full_tests


@pytest.fixture(scope="module")
def data():
    return load_data()


def test_eda_reference(data):
    assert data.shape == (1000, 6)
    assert list(kpis(data).values()) == pytest.approx([1000, 374, 626, .374, 35.489, 919.419])
    assert summarize(data, ["contract"]).rate.tolist() == pytest.approx([284/610, 90/390])
    assert data.loc[data.support_calls.ge(4), "churned"].mean() == pytest.approx(109/144)
    early = data.contract.eq("Month-to-month") & data.tenure_months.le(12)
    assert data.loc[early, "churned"].mean() == pytest.approx(74/96)
    assert data[["tenure_months", "monthly_charges", "support_calls", "churned"]].corr().churned.iloc[:3].tolist() == pytest.approx(
        [-.376303, .281595, .405526], abs=1e-6)


@pytest.mark.parametrize("defect", ["duplicate", "contract", "outcome", "missing", "negative", "fraction"])
def test_schema_rejects_invalid_data(data, tmp_path, defect):
    bad = data.head(3).copy()
    if defect == "duplicate":
        bad.loc[1, "customer_id"] = bad.loc[0, "customer_id"]
    elif defect == "contract":
        bad.loc[0, "contract"] = "Unknown"
    elif defect == "outcome":
        bad.loc[0, "churned"] = 2
    elif defect == "missing":
        bad = bad.drop(columns="customer_id")
    elif defect == "negative":
        bad.loc[0, "support_calls"] = -1
    else:
        bad = bad.assign(monthly_charges=2.5)
    path = tmp_path / "invalid.csv"
    bad.to_csv(path, index=False)
    with pytest.raises(ValueError):
        load_data(path)


def test_tests_and_intervals(data):
    results = full_tests(data)
    assert results == full_tests(data)
    assert [r["statistic"] for r in results] == pytest.approx([55.023953, -13.193885, 9.441674, 169699])
    assert [r["p"] for r in results] == pytest.approx(
        [1.190699e-13, 2.618552e-36, 3.608704e-20, 2.877820e-34], rel=1e-6, abs=0)
    assert [r["effect"] for r in results] == pytest.approx([.23669, -.83856, .60591, .44965], abs=1e-5)
    assert results[1]["difference_ci"] == pytest.approx((-18.492562, -13.703078))
    assert results[2]["difference_ci"] == pytest.approx((162.480299, 247.766356))
    for row in results:
        assert row["adjusted_p"] == pytest.approx(4*row["p"], abs=0)
        lo, hi = row["effect_ci"]
        assert lo < row["effect"] < hi
        assert row["null"] and row["alternative"]


def test_bootstrap_rank_tie_handling(monkeypatch):
    monkeypatch.setattr("dashboard.statistics.RESAMPLES", 7)
    a, b = np.array([0, 2, 2, 7]), np.array([0, 0, 2, 2, 4])
    rng = np.random.default_rng(31)
    reference = [_rank(rng.choice(a, len(a)), rng.choice(b, len(b))) for _ in range(7)]
    assert _rank_bootstrap(a, b, np.random.default_rng(31)) == pytest.approx(reference)


def test_filters_and_fixed_segments(data):
    selection = defaults(data)
    selection.update(status=["Churned"], contract=["One year"], tenure_months=(60, 61))
    selected = apply_filters(data, selection)
    risk = apply_filters(data, selection, include_status=False)
    assert set(selected.churned) <= {1} and set(risk.churned) == {0, 1}
    assert risk.tenure_months.between(60, 61).all()
    edges = charge_edges(data)
    assert list(edges) == [301, 627, 938.5, 1233, 1499]
    segments = segment(risk, edges, range(8))
    assert set(segments.loc[segments.tenure_months.eq(61), "Tenure band"]) == {"61+ months"}
    assert len(segments["Charge band"].cat.categories) == 4
    empty = apply_filters(data, {**selection, "contract": []})
    assert empty.empty and np.isnan(kpis(empty)["rate"])


def test_plotly_categories_and_counts(data):
    labelled = data.assign(Status=data.churned.map({0: "Retained", 1: "Churned"}))
    boxes = comparison(labelled, "tenure_months")
    assert [list(t.x) for t in boxes.data] == [["Retained"], ["Churned"]]
    assert list(boxes.data[0].lowerfence) == [1]
    fig = relationship(labelled, "monthly_charges", "tenure_months")
    starts = [int(label.split("–")[0]) for label in fig.data[0].x]
    assert starts == sorted(starts)
    assert sum(np.asarray(trace.z).sum() for trace in fig.data) == len(data)
    support = rates(summarize(data, ["support_calls"]), "support_calls", "Support")
    assert "6" in support.data[1].x and "n=13" in support.data[1].text[-1]
    assert all("7" not in trace.x for trace in support.data)
    assert any("Hidden" in note.text and "n=1" in note.text for note in support.layout.annotations)


@pytest.mark.parametrize("field", ["tenure_months", "monthly_charges", "support_calls"])
def test_distribution_preserves_counts_and_median(data, field):
    fig = distribution(data[field], field)
    assert sum(fig.data[0].y) == len(data)
    assert fig.layout.shapes[0].x0 == data[field].median()
    single = distribution(data[field].iloc[:1], field)
    assert sum(single.data[0].y) == 1


def test_executive_chart_labels_and_benchmark(data):
    pie = donut(626, 374)
    assert list(pie.data[0].labels) == ["Retained · 626", "Churned · 374"]
    assert "37.4%" in pie.layout.annotations[0].text
    fig = rates(summarize(data, ["support_calls"]), "support_calls", "Support", benchmark=.374)
    assert fig.layout.shapes[0].y0 == .374
    assert fig.data[1].marker.pattern.shape == "/"
    assert fig.data[1].customdata.tolist() == [[13, 13]]


def test_heatmap_and_exports_suppress_rates(data):
    edges = charge_edges(data)
    calls = range(8)
    groups = segment_summary(segment(data, edges, calls), ["support_calls", "Charge band"])
    small = groups.customers.lt(5)
    assert groups.loc[small, ["rate", "churned"]].isna().all().all()
    fig = heatmap(groups, "support_calls", "Charge band", "Segments")
    assert np.isnan(fig.data[0].z[-1]).all()
    assert {"Rate hidden", "Empty"} <= set(fig.data[0].customdata[-1, :, 1])
    csv = pd.read_csv(StringIO(summary_csv(data.head(1), edges, calls)))
    assert csv["Observed churn (fraction)"].isna().all()
    assert csv["Churned customers"].isna().all()
    assert "customer_id" not in pd.read_csv(StringIO(customer_csv(data.head(1))))


@pytest.mark.parametrize("opt,address,expected", [
    ("1", "127.0.0.1", True), ("1", "::1", True), ("1", "0.0.0.0", False),
    (None, "127.0.0.1", False), ("1", None, False),
])
def test_download_gate(opt, address, expected):
    assert local_download_allowed(opt, address) is expected


def test_app_navigation_filter_and_reset(monkeypatch):
    monkeypatch.setenv("CHURN_LOCAL_CUSTOMER_EXPORT", "1")
    get_option = st.get_option
    monkeypatch.setattr(st, "get_option", lambda key: "127.0.0.1" if key == "server.address" else get_option(key))
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=45).run()
    for route, heading in [
        ("", "Telecom Retention Intelligence"), ("behaviour", "Customer Behaviour"),
        ("segmentation", "Customer Segmentation & Risk"), ("statistics", "Statistical Intelligence"),
        ("retention", "Customer Retention Strategy"),
    ]:
        # AppTest's public switch_page only accepts file-based pages.
        app._page_hash = calc_hash(route)
        app.run()
        assert not app.exception
        assert any(heading.replace("&", "&amp;") in node.proto.body for node in app.get("html"))
        assert len(app.get("download_button")) == 1
    app._page_hash = calc_hash("segmentation")
    app.run()
    app.multiselect[1].set_value(["Churned"]).run()
    assert any("1,000 customers" in c.value and "Both churn" in c.value for c in app.caption)
    app.multiselect[0].set_value([]).run()
    assert any("No customers" in item.value for item in app.info)
    app.button[0].click().run()
    assert not app.exception and len(app.multiselect[0].value) == 2
    assert len(app.multiselect[1].value) == 2


def test_original_file_hashes():
    for line in (ROOT / "tests/original-sha256.txt").read_text().splitlines():
        digest, path = line.split(maxsplit=1)
        assert sha256((ROOT / path).read_bytes()).hexdigest() == digest, path


def test_executive_filtered_and_full_dataset_scopes():
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=45).run()
    assert not app.exception
    app.multiselect[0].set_value(["One year"]).run()
    assert not app.exception
    assert app.metric[0].value == "390"
    assert app.metric[1].value == "23.1%"
    assert any("37.4% overall observed churn" in item.value and "46.56%" in item.value
               for item in app.markdown)
    app.button[0].click().run()
    assert not app.exception and app.metric[0].value == "1,000"
