"""Reciprocal rank fusion (similarity/dense.py) on toy rankings; no model is loaded."""
import pytest

from emirati_poetry.similarity.dense import rrf


def test_rrf_scores_and_order():
    f = rrf([["a", "b", "c"], ["b", "c", "d"]], k=60)
    assert f["b"] == pytest.approx(1 / 62 + 1 / 61)
    assert f["a"] == pytest.approx(1 / 61)
    assert f["d"] == pytest.approx(1 / 63)
    assert sorted(f, key=lambda x: -f[x]) == ["b", "c", "a", "d"]


def test_rrf_single_list_keeps_order_and_empty():
    f = rrf([["x", "y", "z"]])
    assert sorted(f, key=lambda x: -f[x]) == ["x", "y", "z"]
    assert rrf([]) == {} and rrf([[], []]) == {}


def test_rrf_symmetric_in_lists():
    a, b = ["p1", "p2", "p3"], ["p3", "p1"]
    assert rrf([a, b]) == pytest.approx(rrf([b, a]))
