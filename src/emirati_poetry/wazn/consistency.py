"""
consistency.py - v3 §11 S5: classes and their references. Every sadr is compared with the poem's other sadrs and every
ajuz with its other ajuz (Bu Nasser, 3 Nov 2026). A mashtour poem is one class (all shatrs); mathluth / marbu' would be one
class per part position (open extension, v3 §13 Q7, accepted). There is no Pattern A/B and no cost for any class.
"""
from collections import Counter

from . import bahr_library as lib

CLASSES = ("sadr", "ajuz", "line")
RANK_SOURCES = ("expert", "owner", "model", "llm_draft")


def class_of(position):
    return {"sadr": "sadr", "ajuz": "ajuz", "mashtour": "line"}.get(position, position)


def reference(lines):
    """lines: [{"khalili", "flags" [..], "source"}] of ONE class. -> {"khalili", "support", "n", "tie": [strings] or []}
    The reference is the most frequent Khalili string among lines with no open rule flag. On a tie: the string that is a
    listed form, then the one carried by an expert reading; if still tied both are reported (status review)."""
    clean = [l for l in lines if l.get("khalili") and not l.get("flags")]
    if not clean:
        return {"khalili": None, "support": 0, "n": len(lines), "tie": []}
    count = Counter(l["khalili"] for l in clean)
    top = max(count.values())
    best = [k for k, v in count.items() if v == top]
    if len(best) > 1:
        listed = [k for k in best if lib.forms_for(k)]
        best = listed or best
    if len(best) > 1:
        expert = [k for k in best if any(l["khalili"] == k and l.get("source") == "expert" for l in clean)]
        best = expert or best
    first = min(best, key=lambda k: next(i for i, l in enumerate(clean) if l["khalili"] == k))
    return {"khalili": first, "support": top, "n": len(lines), "tie": best if len(best) > 1 else []}
