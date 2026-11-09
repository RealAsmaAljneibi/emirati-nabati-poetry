"""
match.py - v3 §11 S6: name the baḥr from the class references; the §8.3 tie-breaks; the custom-pattern fallback.
"""
import difflib
from functools import lru_cache

from . import bahr_library as lib, tafilat as tf


def decide(forms, rhyme_structure=None, bayt_form=None):
    """Apply the §8.3 tie-breaks to the forms that share one Khalili string. -> (forms kept, reason or None).
    Shared templates that cannot be decided are all kept ("report both"; التغرودة / الحدا is deferred, Q3)."""
    groups = {f["shared"] for f in forms if f.get("shared")}
    keep, why = list(forms), None
    if "hilali_manquus" in groups:
        if rhyme_structure == "madmouma":
            keep, why = [f for f in keep if f["form_id"] != "1a"], "madmouma -> المنكوس"
        elif rhyme_structure == "muhmala":
            keep, why = [f for f in keep if f["form_id"] != "2"], "muhmala -> الهلالي"
    if "taghrouda_wanna" in groups:
        if bayt_form == "mathluth":
            keep, why = [f for f in keep if f["form_id"] != "8b"], "mathluth -> الونة"
        elif bayt_form == "mashtour" and rhyme_structure == "taghrouda":
            keep, why = [f for f in keep if f["form_id"] != "6"], "mashtour with one rawi -> التغرودة"
    if "taghrouda_hida" in groups and bayt_form == "mashtour" and rhyme_structure == "taghrouda":
        keep, why = [f for f in keep if f["form_id"] != "9"], "mashtour with one rawi -> التغرودة"
    return keep, why


@lru_cache(maxsize=None)
def segment(khalili):
    """a division of a Khalili string into foot labels (display for a custom pattern, and for any line that is not its class
    reference). Preference `tf.division_key`: fewest non-basic feet, then the longer foot of a pair before the shorter one
    (فاعلاتن over فاعلن, مفاعيلن over فعولن: BN-R 6 Nov 2026, rule 5; the shorter is the fallback), then fewest feet.
    -> tuple of labels, or None when no listed feet tile the string"""
    if not khalili:
        return ()
    best = None
    for k, labels in tf.BY_KHALILI.items():
        if khalili.startswith(k) and labels[0] not in ("فا",):
            rest = segment(khalili[len(k):])
            if rest is None:
                continue
            cand = (labels[0],) + rest
            score = tf.division_key(cand)
            if best is None or score < best[0]:
                best = (score, cand)
    return best[1] if best else None


def nearest(khalili):
    """the nearest named form by similarity: {"form_id", "bahr", "ratio"} or None"""
    if not khalili:
        return None
    f = max(lib.FORMS, key=lambda f: difflib.SequenceMatcher(None, khalili, f["khalili"], autojunk=False).ratio())
    return {"form_id": f["form_id"], "bahr": f["bahr"], "ratio": round(difflib.SequenceMatcher(None, khalili, f["khalili"], autojunk=False).ratio(), 3)}


def _primary_first(forms):
    """owner, 4 Nov 2026: among forms sharing one string, the one built of basic taf'ilat (مستفعلن فاعلاتن فاعلن فعولن مفاعيلن) comes
    first; then the longer foot of a pair (BN-R 6 Nov 2026, rule 5) - the same order as `segment` (tf.division_key)"""
    return sorted(forms, key=lambda f: tf.division_key(f["tafilat"]))


def name_poem(references, rhyme_structure=None, bayt_form="shatrayn"):
    """references {class: khalili}. -> {"bahr", "form_ids" {class: id|None}, "tarooq" {class}, "alternatives", "status", "reason",
    "meter_category", "custom" {class: {tafilat, nearest}}}"""
    out = {"bahr": None, "form_ids": {}, "tarooq": {}, "alternatives": [], "status": "ok", "reason": None, "meter_category": None, "custom": {}}
    kept = {}
    for cls, k in references.items():
        forms = lib.forms_for(k) if k else []
        forms, why = decide(forms, rhyme_structure, bayt_form if bayt_form == "mashtour" else None)
        kept[cls] = _primary_first(forms)
        if why:
            out["reason"] = why
    matched = {c: f for c, f in kept.items() if f}
    if not matched:
        out["bahr"] = None
        out["reason"] = "custom_pattern"
        for cls, k in references.items():
            out["custom"][cls] = {"tafilat": list(segment(k) or []) if k else [], "nearest": nearest(k)}
        return out
    if len(matched) < len(kept):
        out["status"], out["reason"] = "review", "only_" + "_".join(matched) + "_matches"
    pick = {}
    if len(matched) == 2:
        fs, fa = matched["sadr"], matched["ajuz"]
        pairs = [(a, b) for a in fs for b in fa if lib.same_bahr(a, b)]
        if pairs:
            a, b = min(pairs, key=lambda p: (p[0]["form_id"] != p[1]["form_id"], 0))
            pick = {"sadr": a, "ajuz": b}
        else:
            out["status"], out["reason"] = "review", "classes_match_different_bahr"
            pick = {c: f[0] for c, f in matched.items()}
    else:
        pick = {c: f[0] for c, f in matched.items()}
    for cls, f in pick.items():
        out["form_ids"][cls] = f["form_id"]
        out["tarooq"][cls] = f["tarooq"]
    names = list(dict.fromkeys(f["bahr"] for f in pick.values()))
    out["bahr"] = " / ".join(names)
    out["meter_category"] = pick[next(iter(pick))]["meter_category"]
    alts = {f["bahr"] for c in matched for f in matched[c]} - set(names)
    out["alternatives"] = sorted(alts | {f["bahr"] for c in matched for f in matched[c] if f["bahr"] not in names})
    return out
