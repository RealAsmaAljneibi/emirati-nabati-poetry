"""Matcher 3: MinHash-LSH proposes candidate poems (Broder 1997), Smith-Waterman local alignment gives exact spans."""
import random
from collections import defaultdict

from .. import config as _config
from .schema import Match, Matcher, h64

MASK64 = (1 << 64) - 1
NEUTRAL, USED = "\x01", "\x02"


def smith_waterman(a, b, match, mismatch, gap):
    """Best local alignment of a and b. Returns (score, a0, a1, b0, b1) with half-open ranges."""
    n, m = len(a), len(b)
    W = m + 1
    trace = bytearray((n + 1) * W)  # 0 stop, 1 diag, 2 up, 3 left
    prev = [0] * W
    best = (0, 0, 0)
    for i in range(1, n + 1):
        ca, cur = a[i - 1], [0] * W
        for j in range(1, W):
            cb = b[j - 1]
            sc = 0 if (ca == NEUTRAL or cb == NEUTRAL) else (match if ca == cb else mismatch)
            d, u, l = prev[j - 1] + sc, prev[j] + gap, cur[j - 1] + gap
            v, t = (d, 1) if d >= u and d >= l else ((u, 2) if u >= l else (l, 3))
            if v <= 0:
                continue
            cur[j] = v
            trace[i * W + j] = t
            if v > best[0]:
                best = (v, i, j)
        prev = cur
    score, i, j = best
    if score == 0:
        return 0, 0, 0, 0, 0
    ei, ej = i, j
    while trace[i * W + j]:
        t = trace[i * W + j]
        if t == 1:
            i, j = i - 1, j - 1
        elif t == 2:
            i -= 1
        else:
            j -= 1
    return score, i, ei, j, ej


class MinHashSWMatcher(Matcher):
    name = "minhash_sw"

    def __init__(self, cfg=None):
        self.cfg = cfg or _config.load()
        c = self.cfg["minhash"]
        rnd = random.Random(c["seed"])
        self.perms = [(rnd.getrandbits(64) | 1, rnd.getrandbits(64)) for _ in range(c["perms"])]
        self.rows = c["perms"] // c["bands"]
        self.buckets = defaultdict(set)  # (band, rows) -> {(poem_id, chunk start)}
        self.docs = {}

    def _prep(self, doc):
        view, omap = doc.compact(self.cfg)
        masked = doc.masked_positions(omap, self.cfg) if self.cfg["rhyme"]["mask"] else set()
        return view, omap, masked

    def _chunks(self, view, masked):
        c = self.cfg["minhash"]
        sh = c["shingle"]
        for st in range(0, max(len(view) - c["chunk"], 0) + c["stride"], c["stride"]):
            piece = view[st:st + c["chunk"]]
            hs = [h64(piece[i:i + sh]) for i in range(len(piece) - sh + 1)
                  if not any(st + p in masked for p in range(i, i + sh))]
            if len(hs) < 4:
                continue
            sig = tuple(min((a * h + b) & MASK64 for h in hs) for a, b in self.perms)
            yield st, st + len(piece), [(bd, sig[bd * self.rows:(bd + 1) * self.rows]) for bd in range(self.cfg["minhash"]["bands"])]

    def add(self, doc):
        self.docs[doc.poem_id] = doc
        view, _, masked = self._prep(doc)
        for st, _, bands in self._chunks(view, masked):
            for key in bands:
                self.buckets[key].add((doc.poem_id, st))

    def query(self, doc):
        qv, qmap, qmask = self._prep(doc)
        hits = defaultdict(list)  # source -> [(q start, q end, s start)]
        for st, en, bands in self._chunks(qv, qmask):
            cand = set()
            for key in bands:
                cand |= self.buckets.get(key, set())
            for sid, sst in cand:
                if sid != doc.poem_id:
                    hits[sid].append((st, en, sst))
        sw, ch, out = self.cfg["sw"], self.cfg["minhash"]["chunk"], []
        for sid, hl in hits.items():
            sdoc = self.docs[sid]
            sv, smap, smask = self._prep(sdoc)
            pad = sw["pad"]
            q0, q1 = max(min(h[0] for h in hl) - pad, 0), min(max(h[1] for h in hl) + pad, len(qv))
            s0, s1 = max(min(h[2] for h in hl) - pad, 0), min(max(h[2] for h in hl) + ch + pad, len(sv))
            qs = [NEUTRAL if i in qmask else c for i, c in enumerate(qv)]
            ss = [NEUTRAL if i in smask else c for i, c in enumerate(sv)]
            sq, ssp, covered = [], [], 0
            for _ in range(sw["max_spans"]):
                score, a0, a1, b0, b1 = smith_waterman(qs[q0:q1], ss[s0:s1], sw["match"], sw["mismatch"], sw["gap"])
                if score < sw["min_score"] or score < sw["min_identity"] * sw["match"] * max(a1 - a0, b1 - b0):
                    break
                a0, a1, b0, b1 = a0 + q0, a1 + q0, b0 + s0, b1 + s0
                sq += doc.view_spans(qmap, a0, a1)
                ssp += sdoc.view_spans(smap, b0, b1)
                covered += a1 - a0
                for i in range(a0, a1):
                    qs[i] = USED
            if sq:
                out.append(Match(doc.poem_id, sid, self.name, min(covered / max(len(qv) - len(qmask), 1), 1.0), sq, ssp))
        return out
