"""
metrics.py - the headline metric of each task (docs/knowledge/EVALUATION_PROTOCOL.md §4.1) and the uncertainty metrics (§6.2).
Pure functions on numbers and strings; no data, no model, no verse. numpy only.
Convention for uncertainty: u is a score per item, HIGHER = MORE LIKELY WRONG; `correct` is 0 / 1 per item.
"""
import math
from collections import Counter, defaultdict

import numpy as np


# ---------------------------------------------------------------- string distance
def edit_distance(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[-1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def normalised_edit_distance(a, b):
    """edit distance / length of the longer string; 0 for two empty strings"""
    m = max(len(a), len(b))
    return edit_distance(a, b) / m if m else 0.0


# ---------------------------------------------------------------- O3 reading and verdict
def metrical_edit_distance(pred_khalili, gold_khalili):
    """normalised edit distance on the Khalili strings (`/` and `0`) of the predicted and the gold reading. None when a string is missing."""
    if pred_khalili is None or gold_khalili is None:
        return None
    return normalised_edit_distance(pred_khalili, gold_khalili)


def binary_counts(gold, pred):
    tp = sum(1 for g, p in zip(gold, pred) if g and p)
    fp = sum(1 for g, p in zip(gold, pred) if not g and p)
    fn = sum(1 for g, p in zip(gold, pred) if g and not p)
    tn = sum(1 for g, p in zip(gold, pred) if not g and not p)
    return tp, fp, fn, tn


def mcc(gold, pred):
    """Matthews correlation of two boolean sequences; 0 when a margin is empty (the constant predictor scores 0)"""
    tp, fp, fn, tn = binary_counts(gold, pred)
    d = math.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
    return (tp * tn - fp * fn) / d if d else 0.0


def balanced_accuracy(gold, pred):
    tp, fp, fn, tn = binary_counts(gold, pred)
    tpr = tp / (tp + fn) if tp + fn else None
    tnr = tn / (tn + fp) if tn + fp else None
    vals = [v for v in (tpr, tnr) if v is not None]
    return sum(vals) / len(vals) if vals else 0.0


def span_iou(pred_spans, gold_spans):
    """intersection over union of two sets of symbol positions (ints or (start, end) half-open ranges); 1.0 when both are empty"""
    def expand(spans):
        out = set()
        for s in spans:
            out |= set(range(s[0], s[1])) if isinstance(s, (tuple, list)) else {s}
        return out
    p, g = expand(pred_spans), expand(gold_spans)
    u = p | g
    return len(p & g) / len(u) if u else 1.0


def line_exact(gold_states, pred_states):
    """1 when the whole state string of the line is right (the line is the unit for letter states)"""
    return int(list(gold_states) == list(pred_states))


def hter(suggested, confirmed):
    """human-targeted edit rate of one line: characters edited to turn the suggestion into the confirmed reading / length of the confirmed one"""
    return edit_distance(suggested, confirmed) / max(1, len(confirmed))


# ---------------------------------------------------------------- O1 segmentation
def _boundary_vector(n, boundaries):
    v = [0] * (n + 1)
    for b in boundaries:
        if 0 <= b <= n:
            v[b] = 1
    return v


def window_diff(n, gold, pred, k=None):
    """WindowDiff (Pevzner & Hearst 2002) over a text of n positions. gold, pred: iterables of boundary offsets.
    k defaults to half the mean gold segment length. 0 is perfect; 1 is worst."""
    gold, pred = sorted(set(gold)), sorted(set(pred))
    if k is None:
        segs = len(gold) + 1
        k = max(2, int(round(n / segs / 2)))
    g, p = _boundary_vector(n, gold), _boundary_vector(n, pred)
    gc, pc = np.cumsum(g), np.cumsum(p)
    errs, wins = 0, 0
    for i in range(0, n - k + 1):
        wins += 1
        errs += int((gc[i + k] - gc[i]) != (pc[i + k] - pc[i]))
    return errs / wins if wins else 0.0


def pk(n, gold, pred, k=None):
    """Pk (Beeferman et al. 1999): share of windows where gold and prediction disagree on whether the two window ends are in one segment"""
    gold, pred = sorted(set(gold)), sorted(set(pred))
    if k is None:
        k = max(2, int(round(n / (len(gold) + 1) / 2)))
    g, p = np.cumsum(_boundary_vector(n, gold)), np.cumsum(_boundary_vector(n, pred))
    errs, wins = 0, 0
    for i in range(0, n - k + 1):
        wins += 1
        errs += int(((g[i + k] - g[i]) > 0) != ((p[i + k] - p[i]) > 0))
    return errs / wins if wins else 0.0


def boundary_prf(gold, pred, tol=0):
    """boundary precision / recall / F1 with a tolerance in characters (greedy one-to-one matching of nearest pairs)"""
    gold, pred = sorted(set(gold)), sorted(set(pred))
    used, tp = set(), 0
    for p in pred:
        best = None
        for j, g in enumerate(gold):
            if j in used or abs(g - p) > tol:
                continue
            if best is None or abs(g - p) < abs(gold[best] - p):
                best = j
        if best is not None:
            used.add(best); tp += 1
    pr = tp / len(pred) if pred else (1.0 if not gold else 0.0)
    rc = tp / len(gold) if gold else (1.0 if not pred else 0.0)
    return pr, rc, (2 * pr * rc / (pr + rc) if pr + rc else 0.0)


# ---------------------------------------------------------------- O2 clusters (B-cubed)
def bcubed(gold_clusters, pred_clusters):
    """B-cubed precision / recall / F1. Both: dict item -> cluster label over the same items."""
    items = [i for i in gold_clusters if i in pred_clusters]
    gm, pm = defaultdict(set), defaultdict(set)
    for i in items:
        gm[gold_clusters[i]].add(i); pm[pred_clusters[i]].add(i)
    prec = rec = 0.0
    for i in items:
        gs, ps = gm[gold_clusters[i]], pm[pred_clusters[i]]
        inter = len(gs & ps)
        prec += inter / len(ps); rec += inter / len(gs)
    n = len(items)
    if not n:
        return 0.0, 0.0, 0.0
    p, r = prec / n, rec / n
    return p, r, (2 * p * r / (p + r) if p + r else 0.0)


# ---------------------------------------------------------------- ranking (O4, O5, O6)
def average_precision(labels, scores):
    """AP of a ranking: labels 0/1, higher score = more likely positive. Ties are averaged by expected-order (stable midpoint)."""
    labels, scores = np.asarray(labels, int), np.asarray(scores, float)
    if labels.sum() == 0:
        return float("nan")
    order = np.argsort(-scores, kind="mergesort")
    l, s = labels[order], scores[order]
    ap, tp, seen = 0.0, 0, 0
    i = 0
    while i < len(s):
        j = i
        while j < len(s) and s[j] == s[i]:
            j += 1
        grp = l[i:j]; npos = int(grp.sum()); n = j - i
        # expected precision contribution of a tie group: each positive is placed at the average rank within the group
        for t in range(1, npos + 1):
            exp_tp = tp + t
            exp_rank = seen + (t * (n + 1)) / (npos + 1)
            ap += exp_tp / exp_rank
        tp += npos; seen += n
        i = j
    return ap / labels.sum()


def operating_point(labels, scores, recall=0.9):
    """smallest false-alarm rate (share of negatives flagged) at a threshold with recall >= `recall`. Flag = score >= t.
    -> (false_alarm_rate, achieved_recall, threshold) or (nan, nan, nan) when no threshold reaches the recall"""
    labels, scores = np.asarray(labels, int), np.asarray(scores, float)
    pos, neg = labels.sum(), (1 - labels).sum()
    best = None
    for t in sorted(set(scores.tolist())):
        flag = scores >= t
        rec = (flag & (labels == 1)).sum() / pos if pos else 0.0
        far = (flag & (labels == 0)).sum() / neg if neg else 0.0
        if rec >= recall and (best is None or far < best[0] or (far == best[0] and t > best[2])):
            best = (far, rec, t)
    return best if best else (float("nan"), float("nan"), float("nan"))


def ndcg_at_k(gains, k=10, ideal=None):
    """nDCG@k of a ranked list of graded gains (first = top-ranked). The ideal order is `ideal` (the gains of ALL relevant items, so that
    relevant items the system never returned count against it) or, when omitted, the ranked gains sorted descending"""
    def dcg(g):
        return sum((2 ** x - 1) / math.log2(i + 2) for i, x in enumerate(g[:k]))
    best = dcg(sorted(gains if ideal is None else ideal, reverse=True))
    return dcg(gains) / best if best else float("nan")


def recall_at_k(ranked_ids, relevant, k=1):
    return float(any(r in relevant for r in ranked_ids[:k]))


def reciprocal_rank(ranked_ids, relevant):
    for i, r in enumerate(ranked_ids, 1):
        if r in relevant:
            return 1.0 / i
    return 0.0


# ---------------------------------------------------------------- poem level
def band_agreement(gold_bands, pred_bands, order=("balanced", "minor", "partial", "weak")):
    """-> (exact, within one band) over aligned lists"""
    idx = {b: i for i, b in enumerate(order)}
    pairs = [(idx[g], idx[p]) for g, p in zip(gold_bands, pred_bands) if g in idx and p in idx]
    if not pairs:
        return float("nan"), float("nan")
    return sum(g == p for g, p in pairs) / len(pairs), sum(abs(g - p) <= 1 for g, p in pairs) / len(pairs)


# ---------------------------------------------------------------- uncertainty (higher u = more likely wrong)
def _loss(correct):
    return 1 - np.asarray(correct, float)


def rejection_curve(u, correct, steps=None):
    """-> (rejected share array, accuracy of the retained items). Items are rejected from the highest u down."""
    u, c = np.asarray(u, float), np.asarray(correct, float)
    order = np.argsort(u, kind="mergesort")           # most confident first
    c = c[order]
    n = len(c)
    cum = np.cumsum(c)
    kept = np.arange(n, 0, -1)                         # keep the first n-r items
    rej, acc = [], []
    for r in range(0, n):
        k = n - r
        rej.append(r / n); acc.append(cum[k - 1] / k)
    return np.array(rej), np.array(acc)


def risk_coverage(u, correct):
    """-> (coverage array, selective risk array); coverage from small to 1, risk = error rate of the retained items"""
    u, c = np.asarray(u, float), np.asarray(correct, float)
    order = np.argsort(u, kind="mergesort")
    err = 1 - c[order]
    n = len(err)
    cov = np.arange(1, n + 1) / n
    risk = np.cumsum(err) / np.arange(1, n + 1)
    return cov, risk


def risk_coverage_auc(u, correct):
    """area under the risk-coverage curve (lower is better); the AURC of an uninformative score is the overall error rate"""
    cov, risk = risk_coverage(u, correct)
    return float(np.trapezoid(risk, cov)) if hasattr(np, "trapezoid") else float(np.trapz(risk, cov))


def prr(u, correct, max_reject=0.5):
    """Prediction-Rejection Ratio over rejection shares 0..max_reject: (area_method - area_random) / (area_oracle - area_random) of the
    accuracy-after-rejection curves. 1 = as good as the oracle, 0 = random, < 0 = worse than random. nan when all correct or all wrong."""
    c = np.asarray(correct, float)
    n = len(c)
    if n < 4 or c.min() == c.max():
        return float("nan")
    m = int(max_reject * n)

    def area(order_key, tie_key=None):
        o = np.argsort(order_key, kind="mergesort") if tie_key is None else np.lexsort((tie_key, order_key))
        cc = c[o]
        acc = np.cumsum(cc) / np.arange(1, n + 1)           # accuracy of the retained prefix
        keep = np.array([acc[n - r - 1] for r in range(0, m + 1)])
        return float(np.mean(keep))

    uu = np.asarray(u, float)
    if len(np.unique(uu)) < n:                                # ties (a binary flag): average over random tie-breaks, so the order of the lines cannot matter
        rng = np.random.default_rng(0)
        method = float(np.mean([area(uu, rng.random(n)) for _ in range(200)]))
    else:
        method = area(uu)
    oracle = area(1 - c + 1e-9 * np.arange(n) / n)           # all wrong items first to be rejected
    random_acc = float(c.mean())
    d = oracle - random_acc
    return (method - random_acc) / d if d > 1e-12 else float("nan")


def brier(p_correct, correct):
    p, c = np.asarray(p_correct, float), np.asarray(correct, float)
    return float(np.mean((p - c) ** 2))


def reliability_bins(p_correct, correct, bins=5):
    p, c = np.asarray(p_correct, float), np.asarray(correct, float)
    edges = np.linspace(0, 1, bins + 1)
    out = []
    for i in range(bins):
        lo, hi = edges[i], edges[i + 1]
        m = (p >= lo) & ((p < hi) if i < bins - 1 else (p <= hi))
        out.append({"lo": float(lo), "hi": float(hi), "n": int(m.sum()), "conf": float(p[m].mean()) if m.any() else None,
                    "acc": float(c[m].mean()) if m.any() else None})
    return out


def ece(p_correct, correct, bins=5):
    n = len(correct)
    return float(sum(b["n"] / n * abs(b["conf"] - b["acc"]) for b in reliability_bins(p_correct, correct, bins) if b["n"]))


def auroc(labels, scores):
    """ROC AUC with ties counted half; labels 1 = positive (here: the item is wrong)"""
    labels, scores = np.asarray(labels, int), np.asarray(scores, float)
    pos, neg = scores[labels == 1], scores[labels == 0]
    if not len(pos) or not len(neg):
        return float("nan")
    gt = (pos[:, None] > neg[None, :]).sum() + 0.5 * (pos[:, None] == neg[None, :]).sum()
    return float(gt / (len(pos) * len(neg)))


class Isotonic:
    """decreasing isotonic map from u to P(correct) (pool-adjacent-violators), fitted on out-of-fold items"""

    def fit(self, u, correct):
        u, c = np.asarray(u, float), np.asarray(correct, float)
        order = np.argsort(u, kind="mergesort")
        x, y = u[order], c[order]
        # pool equal x first
        xs, ys, ws = [], [], []
        for xi, yi in zip(x, y):
            if xs and xs[-1] == xi:
                ys[-1] = (ys[-1] * ws[-1] + yi) / (ws[-1] + 1); ws[-1] += 1
            else:
                xs.append(xi); ys.append(yi); ws.append(1)
        # PAV for a NON-INCREASING fit
        blocks = [[ys[i], ws[i], [xs[i]]] for i in range(len(xs))]
        out = []
        for b in blocks:
            out.append(b)
            while len(out) >= 2 and out[-2][0] < out[-1][0]:
                a, d = out[-2], out[-1]
                w = a[1] + d[1]
                out[-2:] = [[(a[0] * a[1] + d[0] * d[1]) / w, w, a[2] + d[2]]]
        self.x = np.array([v for b in out for v in b[2]])
        self.y = np.array([b[0] for b in out for _ in b[2]])
        return self

    def predict(self, u):
        u = np.asarray(u, float)
        idx = np.clip(np.searchsorted(self.x, u, side="right") - 1, 0, len(self.x) - 1)
        return self.y[idx]


def selective_accuracy(p_correct, correct, target=0.9):
    """largest coverage whose retained items are >= target correct when items are kept from the highest p down.
    -> (threshold on p, coverage, selective accuracy), or (None, 0, nan) when no prefix reaches the target"""
    p, c = np.asarray(p_correct, float), np.asarray(correct, float)
    order = np.argsort(-p, kind="mergesort")
    cc, pp = c[order], p[order]
    acc = np.cumsum(cc) / np.arange(1, len(cc) + 1)
    ok = np.where(acc >= target)[0]
    if not len(ok):
        return None, 0.0, float("nan")
    k = ok[-1]
    return float(pp[k]), (k + 1) / len(cc), float(acc[k])


# ---------------------------------------------------------------- collapse guard (EVALUATION_PROTOCOL §4)
def collapse_guard(gold_broken, pred_broken):
    """-> (recall of broken lines, recall of sound lines, passes) ; passes when both are >= 0.5"""
    tp, fp, fn, tn = binary_counts(gold_broken, pred_broken)
    rb = tp / (tp + fn) if tp + fn else float("nan")
    rs = tn / (tn + fp) if tn + fp else float("nan")
    return rb, rs, bool(rb >= 0.5 and rs >= 0.5)
