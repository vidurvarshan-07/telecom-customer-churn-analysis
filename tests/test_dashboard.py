import numpy as np
import pytest

from dashboard.exports import local_download_allowed
from dashboard.statistics import _rank, _rank_bootstrap


def test_bootstrap_rank_tie_handling(monkeypatch):
    monkeypatch.setattr("dashboard.statistics.RESAMPLES", 7)
    a, b = np.array([0, 2, 2, 7]), np.array([0, 0, 2, 2, 4])
    rng = np.random.default_rng(31)
    reference = [_rank(rng.choice(a, len(a)), rng.choice(b, len(b))) for _ in range(7)]
    assert _rank_bootstrap(a, b, np.random.default_rng(31)) == pytest.approx(reference)


@pytest.mark.parametrize("opt,address,expected", [
    ("1", "127.0.0.1", True), ("1", "::1", True), ("1", "0.0.0.0", False),
    (None, "127.0.0.1", False), ("1", None, False),
])
def test_download_gate(opt, address, expected):
    assert local_download_allowed(opt, address) is expected
