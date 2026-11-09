"""
tafilat.py - the taf'ilat of v3 §7 as data (config/tafilat_v3.json): six basic, derived forms, the removed labels
(مفاعي, مستف and, since 6 Nov 2026, فاعلا are never emitted: Bu Nasser cancelled the labels another taf'īlah covers), and the
label rule of v3.2 §7.4 for the pair that remains: مستفعْ vs فعْلان (alif + nun) follows the tashkeel.
Each form also carries its syllable notation (`syllabic`, BN-N p.11 second way: ب – 0; wazn/notation.py).
"""
import json
import re
from pathlib import Path

from . import notation

DATA = json.loads((Path(__file__).resolve().parents[1] / "config/tafilat_v3.json").read_text(encoding="utf-8"))
FORMS = DATA["forms"]
REMOVED = DATA["removed"]                              # label -> use instead
PREFER_LONGER = DATA.get("prefer_longer", {}).get("pairs", {})   # shorter label -> the longer form tried first (BN-R 6 Nov, rule 5)
for _f in FORMS:
    _f["syllabic"] = notation.syllabic(_f["khalili"])
BY_LABEL = {f["label"]: f for f in FORMS}
BY_KHALILI = {}
for _f in FORMS:
    BY_KHALILI.setdefault(_f["khalili"], []).append(_f["label"])
_strip = lambda s: re.sub("[ً-ْ]", "", s)


def khalili_of(label):
    return BY_LABEL[_strip(label)]["khalili"]


def syllabic_of(label):
    """the ب – 0 notation of a taf'ilah label"""
    return BY_LABEL[_strip(label)]["syllabic"]


def mudhal_of(label):
    """Bu Nasser, 6 Nov 2026 (rule 4): a shaṭr that ends in two sākins ends in a taf'īlah with ان / ات. -> the listed label whose
    string is this label's string + one sākin (مستفعلن -> مستفعلان, فاعلن -> فاعلان, فاعلاتن -> فاعلاتان, مفاعيلن -> مفاعيلان,
    فعولن -> فعولات, فاعل -> فعلان, مستفعل -> مفعولات, فا -> فاع), or None."""
    k = khalili_of(label) + "0"
    return BY_KHALILI[k][0] if k in BY_KHALILI else None


def is_removed(label):
    return _strip(label) in REMOVED


def division_key(labels):
    """the preference order of a division into feet (BN-R 6 Nov 2026, rule 5; owner 4 Nov): fewest non-basic feet, then the
    fewest uses of the shorter foot of a pair (فاعلن where فاعلاتن could stand, فعولن where مفاعيلن could), then fewest feet,
    then the longer feet first. Smaller is better."""
    labels = [_strip(x) for x in labels]
    return (sum(1 for x in labels if BY_LABEL.get(x, {}).get("kind") != "basic"),
            sum(1 for x in labels if x in PREFER_LONGER),
            len(labels),
            tuple(-len(BY_LABEL[x]["khalili"]) if x in BY_LABEL else 0 for x in labels))


def default_label(khalili):
    """the label with no other information: the basic form of that rhythm, else the first form listed in the notes"""
    return BY_KHALILI[khalili][0] if khalili in BY_KHALILI else None


def tile(khalili, labels):
    """check that the labels' strings concatenate to `khalili`; -> spans [[first,last]] or None"""
    pos, spans = 0, []
    for lab in labels:
        k = khalili_of(lab)
        if khalili[pos:pos + len(k)] != k:
            return None
        spans.append([pos, pos + len(k) - 1])
        pos += len(k)
    return spans if pos == len(khalili) else None


def resolve_label(label, symbols):
    """The same-rhythm pair by tashkeel. `symbols` are the symbols of this taf'ila (with their letters).
    /0/00 : alif then nun -> فعلان, else مستفع. (/0//0 is always فاعلن: فاعلا was cancelled by Bu Nasser, 6 Nov 2026.)
    Anything else keeps its label. -> (label, origin) with origin "engine" if the tashkeel decided it, else "template"."""
    k = BY_LABEL[_strip(label)]["khalili"]
    if not symbols:
        return _strip(label), "template"
    last = symbols[-1]["letter"]
    if k == "/0/00" and len(symbols) >= 2:
        if (symbols[-2]["letter"], last) == ("ا", "ن"):
            return "فعلان", "engine"
        if last != "ن":
            return "مستفع", "engine"
    return _strip(label), "template"
