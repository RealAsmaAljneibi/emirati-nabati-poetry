"""Rule-based relation labels (Phase 1). Evidence for a human, never a verdict.

Order: riwaya_variant, known_exchange (D1: quoted_in_exchange), possible_exchange (D2), self_reuse, formulaic, concern.
`addressee` links are not reuse relations and never reach this module.
"""
from collections import Counter
from dataclasses import replace

from .. import config as _config
from ..normalise import to_matching_view
from .wordgram import tokens

EXCHANGE_TYPES = ("mujarah", "mushakah", "maradda")
QUOTED_REASON = "تضمين في مساجلة"


def rhyme_key(doc, cfg):
    """Approximate rawī: last letter of the ʿajuz's last word, after one final long vowel. TODO(expert): confirm."""
    c = Counter()
    for h in doc.hemistichs:
        if h.position != "ajuz":
            continue
        view, _ = to_matching_view(h.text, None, cfg)
        w = view.split(" ")[-1] if view else ""
        if cfg["rhyme"]["rawi_strip_final_vowel"] and len(w) > 2 and w[-1] in "اوي":
            w = w[:-1]
        if w:
            c[w[-1]] += 1
    return c.most_common(1)[0][0] if c else None


def formulaic_ranges(doc, stoplist, cfg):
    """Stream-view token ranges [(start, end)] covered by an approved formulaic n-gram."""
    if not stoplist:
        return []
    w = cfg["wordgram"]
    n = cfg["stoplist"]["n"]
    view, omap = doc.stream(cfg)
    toks = tokens(view, w["clitics"], w["min_stem"])
    out = []
    for i in range(len(toks) - n + 1):
        if " ".join(t[0] for t in toks[i:i + n]) in stoplist:
            out.append((omap[toks[i][1]], omap[toks[i + n - 1][2] - 1] + 1))
    return out


class Labeller:
    def __init__(self, docs, cfg=None, cues=None, stoplist=None):
        self.cfg = cfg or _config.load()
        self.docs = docs
        self.cues = set(cues if cues is not None else _config.load_toml(self.cfg["cues"]["file"]).get("cues", []))
        self.stoplist = set(stoplist or ())
        self._rhyme = {}
        self._formulaic = {}

    def _rk(self, doc):
        if doc.poem_id not in self._rhyme:
            self._rhyme[doc.poem_id] = rhyme_key(doc, self.cfg)
        return self._rhyme[doc.poem_id]

    def _fr(self, doc):
        if doc.poem_id not in self._formulaic:
            self._formulaic[doc.poem_id] = formulaic_ranges(doc, self.stoplist, self.cfg)
        return self._formulaic[doc.poem_id]

    def _has_cue(self, *docs):
        _, toks = None, set()
        for d in docs:
            view, _ = to_matching_view(d.meta.get("title") or "", None, self.cfg)
            toks |= set(view.split(" "))
        return bool(self.cues & toks)

    def _covers_whole_hemistich(self, m, sdoc):
        frac = self.cfg["thresholds"]["quote_min_hemistich_fraction"]
        length = {h.hemistich_id: len(h.text) for h in sdoc.hemistichs}
        return any(s["hemistich_id"] in length and (s["end"] - s["start"]) >= frac * length[s["hemistich_id"]]
                   for s in m.spans_source)

    def _in_formulaic(self, m, qdoc):
        ranges = self._fr(qdoc)
        if not ranges or not m.spans_query:
            return False
        starts = dict(zip((h.hemistich_id for h in qdoc.hemistichs), qdoc.starts))
        return all(any(a <= starts[s["hemistich_id"]] + s["start"] and starts[s["hemistich_id"]] + s["end"] <= b
                       for a, b in ranges) for s in m.spans_query)

    def label(self, m):
        q, s = self.docs[m.query_id], self.docs[m.source_id]
        qm, sm = q.meta, s.meta
        same_group = bool(qm.get("group_id")) and qm.get("group_id") == sm.get("group_id")
        same_poet = bool(qm.get("poet")) and qm.get("poet") == sm.get("poet")
        lt = sm.get("link_type") or qm.get("link_type")
        if m.score < self.cfg["thresholds"]["report_min"]:
            return replace(m, relation_label="below_threshold", excluded=True, exclusion_reason="below report threshold")
        if same_group and lt == "riwaya" and same_poet:
            return replace(m, relation_label="riwaya_variant", excluded=True, exclusion_reason="another version of the same poem")
        if same_group and lt in EXCHANGE_TYPES:
            if self._covers_whole_hemistich(m, s):  # D1
                return replace(m, relation_label="quoted_in_exchange", excluded=True, exclusion_reason=QUOTED_REASON)
            return replace(m, relation_label="known_exchange", excluded=True, exclusion_reason=f"known exchange ({lt})")
        if (not same_poet and self._rk(q) is not None and self._rk(q) == self._rk(s)
                and m.score < self.cfg["thresholds"]["possible_exchange_overlap"] and self._has_cue(q, s)):
            return replace(m, relation_label="possible_exchange", excluded=True,
                           exclusion_reason="routed to /curation, never flagged")
        if same_poet:
            return replace(m, relation_label="self_reuse")
        if self._in_formulaic(m, q):
            return replace(m, relation_label="formulaic", excluded=True, exclusion_reason="corpus-frequency formulaic phrase")
        if m.score >= self.cfg["thresholds"]["concern"]:
            return replace(m, relation_label="concern")
        return replace(m, relation_label="below_threshold", excluded=True, exclusion_reason="below concern threshold")
