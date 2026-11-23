"""pipeline/eval/metrics.py: the headline metric of each task and the uncertainty metrics, on tiny symbol/number examples (no verse)."""
import math, os, sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "pipeline", "eval"))
import metrics as m


def test_metrical_edit_distance_counts_only_the_meter():
    assert m.metrical_edit_distance("//0/0", "//0/0") == 0
    assert m.metrical_edit_distance("//0/0", "//0//") == pytest.approx(1 / 5)
    assert m.metrical_edit_distance(None, "/0") is None


def test_mcc_constant_predictor_is_zero_and_perfect_is_one():
    gold = [0, 0, 0, 0, 0, 0, 0, 1]
    assert m.mcc(gold, [0] * 8) == 0.0
    assert m.mcc(gold, gold) == 1.0
    assert m.mcc(gold, [1 - g for g in gold]) == -1.0
    assert m.balanced_accuracy(gold, [0] * 8) == 0.5


def test_span_iou_and_line_exact_and_hter():
    assert m.span_iou([(2, 5)], [(3, 6)]) == pytest.approx(2 / 4)
    assert m.span_iou([], []) == 1.0
    assert m.span_iou([1, 2], [3]) == 0.0
    assert m.line_exact(["a", "b"], ["a", "b"]) == 1 and m.line_exact(["a", "b"], ["a", "c"]) == 0
    assert m.hter("abcd", "abxd") == pytest.approx(1 / 4)


def test_windowdiff_credits_near_misses_where_f1_does_not():
    n = 100
    gold = [20, 40, 60, 80]
    exact, near, far = [20, 40, 60, 80], [21, 41, 61, 81], [5, 33, 70, 95]
    assert m.window_diff(n, gold, exact) == 0
    assert m.window_diff(n, gold, near) < m.window_diff(n, gold, far)
    assert m.boundary_prf(gold, near, tol=0)[2] == 0.0           # F1 sees a total miss
    assert m.boundary_prf(gold, near, tol=2)[2] == 1.0
    assert m.pk(n, gold, exact) == 0


def test_bcubed():
    gold = {"a": 1, "b": 1, "c": 2, "d": 2}
    assert m.bcubed(gold, {"a": "x", "b": "x", "c": "y", "d": "y"}) == (1.0, 1.0, 1.0)
    p, r, f = m.bcubed(gold, {k: "x" for k in gold})              # everything in one cluster: perfect recall, half precision
    assert (p, r) == (0.5, 1.0)
    p, r, f = m.bcubed(gold, {k: k for k in gold})                # singletons: perfect precision, half recall
    assert (p, r) == (1.0, 0.5)


def test_average_precision_and_operating_point():
    assert m.average_precision([1, 0, 0, 0], [0.9, 0.5, 0.4, 0.1]) == 1.0
    assert m.average_precision([0, 0, 0, 1], [0.9, 0.5, 0.4, 0.1]) == pytest.approx(0.25)
    # a tie of one positive with three negatives sits in the middle of its group, not first
    assert m.average_precision([1, 0, 0, 0], [1, 1, 1, 1]) < 1.0
    far, rec, t = m.operating_point([1, 1, 0, 0, 0, 0], [0.9, 0.7, 0.8, 0.2, 0.1, 0.1], recall=0.9)
    assert rec == 1.0 and far == pytest.approx(1 / 4)
    assert math.isnan(m.operating_point([1, 1], [0.1, 0.1], recall=1.0)[0]) is False


def test_ndcg_and_ranks():
    assert m.ndcg_at_k([3, 2, 1, 0]) == pytest.approx(1.0)
    assert m.ndcg_at_k([0, 1, 2, 3]) < 1.0
    assert m.reciprocal_rank(["a", "b", "c"], {"c"}) == pytest.approx(1 / 3)
    assert m.recall_at_k(["a", "b"], {"b"}, 1) == 0 and m.recall_at_k(["a", "b"], {"b"}, 2) == 1


def test_band_agreement():
    ex, one = m.band_agreement(["balanced", "minor", "weak"], ["balanced", "partial", "weak"])
    assert ex == pytest.approx(2 / 3) and one == 1.0


def test_prr_is_one_for_the_oracle_zero_for_random_and_negative_for_the_reverse():
    rng = np.random.default_rng(0)
    c = (rng.random(400) > 0.3).astype(int)
    assert m.prr(1 - c, c) == pytest.approx(1.0, abs=1e-6)
    assert abs(m.prr(rng.random(400), c)) < 0.2
    assert m.prr(c, c) < 0                                         # u high on correct items is worse than random
    assert math.isnan(m.prr([0.1, 0.2, 0.3, 0.4], [1, 1, 1, 1]))


def test_risk_coverage_and_selective_accuracy():
    c = np.array([1, 1, 1, 0, 0, 1, 0, 1])
    good = 1 - c
    assert m.risk_coverage_auc(good, c) < m.risk_coverage_auc(np.zeros(8), c) + 1e-9
    assert m.risk_coverage_auc(c, c) > m.risk_coverage_auc(good, c)
    t, cov, acc = m.selective_accuracy(1 - good + 0.0, c, target=0.9)
    assert acc >= 0.9


def test_isotonic_is_decreasing_and_brier_ece_behave():
    rng = np.random.default_rng(1)
    u = rng.random(500)
    c = (rng.random(500) > u).astype(int)                          # the higher u, the more often wrong
    iso = m.Isotonic().fit(u, c)
    grid = iso.predict(np.linspace(0, 1, 50))
    assert np.all(np.diff(grid) <= 1e-12)
    p = iso.predict(u)
    assert m.brier(p, c) < m.brier(np.full(500, c.mean()) + 0.0, c) + 1e-9
    assert m.ece(c.astype(float), c) == 0.0


def test_collapse_guard():
    gold = [1] * 5 + [0] * 95
    rb, rs, ok = m.collapse_guard(gold, [0] * 100)
    assert rb == 0 and rs == 1 and not ok
    assert m.collapse_guard(gold, gold)[2]
