"""
tafilat.py - the taf'ilat of v3 §7 as data (config/tafilat_v3.json): six basic, derived forms, the removed labels
(مفاعي and مستف are never emitted), and the label rule of v3.2 §7.4: forms with the same rhythm stay separate and the
label follows the tashkeel (فاعلن ends in nun sakin, فاعلا ends in a madd alif; مستفعْ vs فعْلان = alif + nun).
"""
import json
import re
from pathlib import Path

DATA = json.loads((Path(__file__).resolve().parents[1] / "config/tafilat_v3.json").read_text(encoding="utf-8"))
FORMS = DATA["forms"]
REMOVED = DATA["removed"]                              # label -> use instead
BY_LABEL = {f["label"]: f for f in FORMS}
BY_KHALILI = {}
for _f in FORMS:
    BY_KHALILI.setdefault(_f["khalili"], []).append(_f["label"])
_strip = lambda s: re.sub("[ً-ْ]", "", s)


def khalili_of(label):
    return BY_LABEL[_strip(label)]["khalili"]


def is_removed(label):
    return _strip(label) in REMOVED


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
    """The same-rhythm pairs by tashkeel. `symbols` are the symbols of this taf'ila (with their letters).
    /0//0 : last letter madd alif -> فاعلا, a sakin nun -> فاعلن. /0/00 : alif then nun -> فعلان, else مستفع.
    Anything else keeps its label. -> (label, origin) with origin "engine" if the tashkeel decided it, else "template"."""
    k = BY_LABEL[_strip(label)]["khalili"]
    if not symbols:
        return _strip(label), "template"
    last = symbols[-1]["letter"]
    if k == "/0//0":
        if last == "ا":
            return "فاعلا", "engine"
        if last == "ن":
            return "فاعلن", "engine"
    if k == "/0/00" and len(symbols) >= 2:
        if (symbols[-2]["letter"], last) == ("ا", "ن"):
            return "فعلان", "engine"
        if last != "ن":
            return "مستفع", "engine"
    return _strip(label), "template"
