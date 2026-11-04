"""
zihaf.py - the zihāf layer (METHODOLOGY §11.2; config/zihaf_v1.json, video source received 4 Nov 2026, Asma's decision to apply).
A zihāf drops the sākin of a sabab khafīf inside a foot; the watad is never touched. The engine compares a line with the class
reference FOOT BY FOOT: each reference foot may stand as itself or as one of its listed variants. A variant in the last foot acts
like an ʿilla (it must repeat in every bayt), so it is never accepted silently: the line goes to review (reason zihaf_at_end).
The خبب variants apply only when the poem's baḥr is الخبب / المحاورة. Nothing here edits a reading; R1 still rules.
"""
import json, os
from functools import lru_cache

from . import tafilat as tf, match

CFG = json.load(open(os.path.join(os.path.dirname(__file__), "..", "config", "zihaf_v1.json"), encoding="utf-8"))
VARIANTS = CFG["variants"]


def feet_of(ref, labels=None):
    """-> [(label, (a, b))] the reference tiled into feet: the given labels (library form / Asma's anchor) or the primary-first segmentation"""
    names = list(labels or match.segment(ref) or [])
    spans = tf.tile(ref, names) if names else None
    return list(zip(names, spans)) if spans else []


def fit(line, ref, labels=None, bahr=None):
    """-> list of zihāf uses [{"foot", "label", "variant", "name", "at_end"}] when `line` equals `ref` with listed zihāfāt (empty list
    when equal outright), else None. Fewest zihāfāt wins."""
    feet = feet_of(ref, labels)
    if not feet:
        return [] if line == ref else None
    khabab = bool(bahr) and ("الخبب" in bahr or "المحاورة" in bahr)
    n = len(feet)

    @lru_cache(maxsize=None)
    def rec(i, pos):
        if i == n:
            return [] if pos == len(line) else None
        label, (a, b) = feet[i]
        orig = ref[a:b + 1]
        best = None
        if line.startswith(orig, pos):
            best = rec(i + 1, pos + len(orig))
        for v in VARIANTS.get(label, []):
            if v["scope"] == "khabab" and not khabab:
                continue
            if line.startswith(v["khalili"], pos):
                r = rec(i + 1, pos + len(v["khalili"]))
                if r is not None:
                    cand = [{"foot": i + 1, "label": label, "variant": v["label"], "name": v["name"], "at_end": i == n - 1, "scope": v["scope"]}] + r
                    if best is None or len(cand) < len(best):
                        best = cand
        return best
    return rec(0, 0)
