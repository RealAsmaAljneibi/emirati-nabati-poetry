"""
segment_meter.py - cut a paragraph (a poem with no line breaks and no wide gaps) into hemistichs by the meter. Deterministic, no model, no LLM.
Input: the words of the reading, in order. For every candidate run of words the Khalīlī string is scanned and its edit distance to the nearest
baḥr form is the cost of calling that run one hemistich; dynamic programming picks the cuts with the lowest total cost.
No single baḥr is chosen (10 Nov 2026, owner: "not the bahr yet"): every run is compared with every form of the library. Cues, each switchable:
  meter   the edit distance of a run's Khalīlī string to the nearest form (rule 1, the sliding window; rules 3 and 6 of the owner's list are the
          length bounds MAX_LEN / MIN_LEN and the cap on the run's metrical length);
  rhyme   a second pass finds the letter most second hemistichs end on and charges RHYME for a second hemistich that ends on another letter (rule 4);
  size    the same pass charges SIZE per symbol for a hemistich whose metrical length is far from the poem's median, so the sadr and the ʿajuz
          weigh alike (rule 2).
Bayts are every second hemistich (the dynamic programme keeps the parity, so the rhyme charge falls on the right hemistichs). Flags and verdicts are not produced here; this only proposes where the shaṭrs end, for the owner to confirm.
"""
import collections

from .wazn import bahr_library as lib, engine, khalili

MAX_LEN, MIN_LEN, LAM = 12, 2, 1.0


def edit_distance(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[-1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def dp_cut(n, span_cost, max_len=MAX_LEN, min_len=MIN_LEN, lam=LAM):
    """n items, span_cost(i, j) for the run [i, j) -> list of (start, end) with the lowest total cost + lam per run"""
    INF = float("inf")
    best, back = [0.0] + [INF] * n, [0] * (n + 1)
    for j in range(1, n + 1):
        for i in range(max(0, j - max_len), j - min_len + 1):
            if best[i] == INF:
                continue
            c = best[i] + span_cost(i, j) + lam
            if c < best[j]:
                best[j], back[j] = c, i
    if best[n] == INF:                                    # fewer than min_len words left over: one run
        return [(0, n)] if n else []
    out, j = [], n
    while j:
        out.append((back[j], j)); j = back[j]
    return out[::-1]

RHYME, SIZE, LEN_SLACK = 1.5, 0.3, 4


def _last_letter(words):
    w = [c for c in words[-1] if "ء" <= c <= "ي" and c != "ـ"]
    return w[-1] if w else ""


def dp_cut_paired(n, span_cost, ajuz_extra, max_len=MAX_LEN, min_len=MIN_LEN, lam=LAM):
    """like dp_cut, but runs alternate sadr / ʿajuz; ajuz_extra(i, j) is added for a run in the ʿajuz place"""
    INF = float("inf")
    best = [[INF, INF] for _ in range(n + 1)]; back = [[None, None] for _ in range(n + 1)]
    best[0][0] = 0.0
    for j in range(1, n + 1):
        for i in range(max(0, j - max_len), j - min_len + 1):
            for q in (0, 1):
                if best[i][q] == INF:
                    continue
                c = best[i][q] + span_cost(i, j) + lam + (ajuz_extra(i, j) if q == 1 else 0.0)
                if c < best[j][1 - q]:
                    best[j][1 - q], back[j][1 - q] = c, (i, q)
    q = 0 if best[n][0] <= best[n][1] else 1
    if best[n][q] == INF:
        return [(0, n)] if n else []
    out, j = [], n
    while j:
        i, pq = back[j][q]; out.append((i, j)); j, q = i, pq
    return out[::-1]


class Segmenter:
    def __init__(self, forms=None):
        self.forms = forms or lib.FORMS
        self._metrical, self._dist = {}, {}
        self.max_form = max(len(f["khalili"]) for f in self.forms)

    def metrical(self, words):
        key = " ".join(words)
        if key not in self._metrical:
            r = khalili.scan_symbols(key)
            self._metrical[key] = engine.fold(r["khalili"], r["symbols"])[0] if r else ""
        return self._metrical[key]

    def nearest(self, m, forms=None):
        forms = forms or self.forms
        key = (m, id(forms))
        if key not in self._dist:
            self._dist[key] = min(((edit_distance(m, f["khalili"]), f["form_id"]) for f in forms if abs(len(m) - len(f["khalili"])) <= 6), default=(99, None))
        return self._dist[key]

    def _cost(self, words):
        def cost(i, j):
            m = self.metrical(words[i:j])
            return 99 if len(m) > self.max_form + LEN_SLACK else self.nearest(m)[0]
        return cost

    def run(self, words, rhyme=True, size=True):
        """-> {"spans": [(start, end)], "forms": [form_id], "bayts": [(start, end)], "rhyme_letter": str}"""
        cost = self._cost(words)
        spans = dp_cut(len(words), cost)                                   # pass 1: the meter alone
        info = {"rhyme_letter": None}
        if rhyme or size:
            seconds = [_last_letter(words[i:j]) for k, (i, j) in enumerate(spans) if k % 2 == 1]
            top = collections.Counter(seconds).most_common(1)
            rl = top[0][0] if top and top[0][1] >= 0.5 * len(seconds) else None
            lens = sorted(len(self.metrical(words[i:j])) for i, j in spans)
            med = lens[len(lens) // 2] if lens else 0
            info["rhyme_letter"] = rl
            def extra(i, j):
                e = 0.0
                if rhyme and rl and _last_letter(words[i:j]) != rl:
                    e += RHYME
                return e
            def sized(i, j):
                return cost(i, j) + (SIZE * max(0, abs(len(self.metrical(words[i:j])) - med) - 1) if size else 0)
            spans = dp_cut_paired(len(words), sized, extra)                # pass 2: rhyme and equal size
        ids = [self.nearest(self.metrical(words[i:j]))[1] for i, j in spans]
        bayts = [(spans[k][0], spans[min(k + 1, len(spans) - 1)][1]) for k in range(0, len(spans), 2)]
        return {"spans": spans, "forms": ids, "bayts": bayts, **info}
