"""
khalili.py - letter states -> the Khalili string ("/" moving, "0" still) with a per-symbol map (v3 §4, §11 S2).
Each symbol keeps: the letter, its word number, its character index in the reading (L3) and, when original_text is
given, the character index of the matching letter in the book text (L0).
"""
import difflib
import unicodedata

from .letter_states import pronounced

LETTERS = set(chr(c) for c in range(0x0621, 0x064B)) - {"ـ"} | {"ٱ", "چ", "گ", "ڤ", "ی", "ک"}
_EQ_BASE = {"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ة": "ه",
            "ؤ": "ء", "ئ": "ء", "ک": "ك"}
_AS_ALIF = str.maketrans({**_EQ_BASE, "ى": "ا", "ی": "ي"})
_AS_YA = str.maketrans({**_EQ_BASE, "ى": "ي", "ی": "ي"})


def _skeleton(text):
    return [(ch, i) for i, ch in enumerate(text) if ch in LETTERS]


def l0_map(original, reading):
    """reading char index -> original char index, for the letters both texts share (equal blocks of an alignment of the two
    letter skeletons; quotation marks, spaces, tatweel and diacritics never count)."""
    o, r = _skeleton(unicodedata.normalize("NFC", original or "")), _skeleton(unicodedata.normalize("NFC", reading or ""))
    best = None
    for eq in (_AS_ALIF, _AS_YA):
        sm = difflib.SequenceMatcher(None, [c.translate(eq) for c, _ in o], [c.translate(eq) for c, _ in r], autojunk=False)
        ops = sm.get_opcodes()
        score = sum(i2 - i1 for tag, i1, i2, _, _ in ops if tag == "equal")
        if best is None or score > best[0]:
            best = (score, ops)
    out = {}
    for tag, i1, i2, j1, j2 in best[1]:
        if tag == "equal":
            for a, b in zip(range(i1, i2), range(j1, j2)):
                out[r[b][1]] = o[a][1]
    return out


def scan_symbols(reading, original=None, source="owner"):
    """-> {"khalili": str, "symbols": [{"letter","state","idx","word","l0"}], "dropped": [...]}; None for an empty reading."""
    if not (reading or "").strip():
        return None
    syms, dropped = pronounced(reading, source)
    m = l0_map(original, reading) if original else {}
    for s in syms:
        s["l0"] = m.get(s["idx"])
    return {"khalili": "".join(s["state"] for s in syms), "symbols": syms, "dropped": dropped}


def l0_spans(symbols, first, last, original):
    """character span(s) in the book text for symbols first..last (inclusive): [[start, end)] merged; [] if unmapped."""
    idx = sorted({s["l0"] for s in symbols[first:last + 1] if s.get("l0") is not None})
    if not idx:
        return []
    start, end = idx[0], idx[-1] + 1
    text = original or ""
    while end < len(text) and unicodedata.combining(text[end]):
        end += 1
    return [[start, end]]
