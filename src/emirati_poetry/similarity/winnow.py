"""Matcher 2: winnowing (Schleimer, Wilkerson & Aiken 2003) on character k-grams of the compact matching view."""
from collections import defaultdict

from .. import config as _config
from .schema import Match, Matcher, h64

INF = 1 << 64


def fingerprints(s, k, w, masked=()):
    """[(position, hash)] chosen by winnowing. A k-gram touching a masked position can never be chosen."""
    if len(s) < k:
        return []
    hs = [INF if any(p in masked for p in range(i, i + k)) else h64(s[i:i + k]) for i in range(len(s) - k + 1)]
    w = min(w, len(hs))
    chosen = {}
    for i in range(len(hs) - w + 1):
        j = min(range(i, i + w), key=lambda t: (hs[t], -t))  # rightmost minimum
        if hs[j] != INF:
            chosen[j] = hs[j]
    return sorted(chosen.items())


def chain(pairs, k, w):
    """Group (qpos, spos) pairs into runs that advance together; returns [(q0, q1, s0, s1, hits)]."""
    pairs = sorted(set(pairs))
    runs, cur = [], None
    for q, s in pairs:
        if cur and 0 < q - cur[1] <= k + w and 0 < s - cur[3] <= (q - cur[1]) + w:
            cur[1], cur[3], cur[4] = q, s, cur[4] + 1
        else:
            cur = [q, q, s, s, 1]
            runs.append(cur)
    return [(a, b + k, c, d + k, n) for a, b, c, d, n in runs]


class WinnowMatcher(Matcher):
    name = "winnow"

    def __init__(self, cfg=None):
        self.cfg = cfg or _config.load()
        self.k, self.w = self.cfg["winnow"]["k"], self.cfg["winnow"]["window"]
        self.index = defaultdict(list)  # hash -> [(poem_id, pos)]
        self.docs = {}

    def _prints(self, doc):
        view, omap = doc.compact(self.cfg)
        masked = doc.masked_positions(omap, self.cfg) if self.cfg["rhyme"]["mask"] else ()
        return omap, fingerprints(view, self.k, self.w, masked)

    def add(self, doc):
        self.docs[doc.poem_id] = doc
        for pos, h in self._prints(doc)[1]:
            self.index[h].append((doc.poem_id, pos))

    def query(self, doc):
        qmap, qp = self._prints(doc)
        per_src = defaultdict(list)
        for qpos, h in qp:
            for sid, spos in self.index.get(h, ()):
                if sid != doc.poem_id:
                    per_src[sid].append((qpos, spos))
        out = []
        for sid, pairs in per_src.items():
            sdoc = self.docs[sid]
            smap = sdoc.compact(self.cfg)[1]
            runs = [r for r in chain(pairs, self.k, self.w) if r[4] >= self.cfg["winnow"]["min_hits"]]
            if not runs:
                continue
            hit_q = {q for q, _ in pairs}
            score = len(hit_q) / max(len(qp), 1)
            out.append(Match(doc.poem_id, sid, self.name, score,
                             [s for r in runs for s in doc.view_spans(qmap, r[0], r[1])],
                             [s for r in runs for s in sdoc.view_spans(smap, r[2], r[3])]))
        return out
