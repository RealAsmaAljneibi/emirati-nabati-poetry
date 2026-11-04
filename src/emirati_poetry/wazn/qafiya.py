"""
qafiya.py - the rhyme according to Bu Nasser's notes (BN-N pp.5-6) and the Khalili definition.
 * qafiya = the repeated letters at the ends of the shatrs; it is the last word. The sadr rhyme is الناعشة, the ajuz rhyme
   القارعة / الجارعة.
 * six rhyme letters (standard definitions, owner 3 Nov 2026): الروي (the letter the rhyme is built on), الوصل (the madd letter
   or ha' that arises from a moving rawi), الخروج (the madd after a ha' wasl), الردف (a madd letter right before the rawi),
   التأسيس (an alif two letters before the rawi) and الدخيل (the moving letter between the ta'sis and the rawi).
 * poem rhyme structure: muhmala (only the qari'a binds), madmouma / malmuma (both rhymes in all abyat), taghrouda
   (every shatr on one rawi, mashtour).
 * a ṣadr-ending mismatch in a muhmala poem is NOT a qafiya kasr.
 * دوس القافية (الإيطاء): the same rhyme word with the same meaning repeated; allowed after the 7th bayt or with another meaning
   (jinas). The engine only flags `possible_dous` when the same rhyme-word string recurs within 7 abyat; a human judges.
 * a poem of fewer than 7 abyat is a قطعة, not a قصيدة (BN-N p.5).
 * عسف القافية is not machine-detectable in Phase 1.
Rhyme is phonetic: it is read from the pronounced letters, never from the book spelling (S1:1729). The rhyme comparison
treats ض/ظ as one letter (the Emirati dialect, S1:1505). Mismatches are evidence for a human, never an automatic verdict.
"""
from collections import Counter

MADD = {"ا", "و", "ي", "ى"}
EQ = str.maketrans({"ض": "ظ", "ى": "ي", "أ": "ا", "إ": "ا", "آ": "ا"})


def _norm(c):
    return c.translate(EQ)


def features(symbols):
    """The rhyme features of one shatr from its pronounced symbols (last word). -> dict or None.
    tail = Khalili: from the last sakin back to the previous sakin, with the moving letter before it (letters only)."""
    if not symbols:
        return None
    word = [s for s in symbols if s["word"] == symbols[-1]["word"]]
    e = len(word) - 1
    while e >= 0 and word[e]["state"] != "0":
        e -= 1
    if e < 0:
        return {"word": "".join(s["letter"] for s in word), "tail": "", "last": _norm(word[-1]["letter"]), "state": "/", "rawi": None,
                "radf": None, "tasis": None, "dakhil": None, "wasl": None, "khuruj": None}
    p = e - 1
    while p >= 0 and word[p]["state"] != "0":
        p -= 1
    start = max(0, p - 1) if p >= 0 else 0
    tail = "".join(_norm(s["letter"]) for s in word[start:e + 1])
    last = word[-1]
    f = {"word": "".join(_norm(s["letter"]) for s in word), "tail": tail, "last": _norm(last["letter"]), "state": last["state"],
         "rawi": None, "radf": None, "tasis": None, "dakhil": None, "wasl": None, "khuruj": None, "end_madd": last["letter"] in MADD and last["state"] == "0"}
    return f


def rawi_choice(feats):
    """Poem-level: when the class ends in a madd letter after a moving letter, is the madd the rawi (alif-rawi) or a wasl letter
    after a fixed consonant? If the consonant before the madd is the same in at least 75% of the lines, it is the rawi and the
    madd is the wasl; otherwise the madd letter is the rawi (owner pattern P9: the rhyme ends in the madd letter)."""
    ends = [f for f in feats if f and f.get("end_madd")]
    if not ends or len(ends) < 0.75 * len(feats):
        return "last"
    prev = Counter(f["tail"][-2:-1] for f in ends if len(f["tail"]) >= 2)
    if prev and prev.most_common(1)[0][1] >= 0.75 * len(ends):
        return "before_madd"
    return "last"


def with_letters(f, mode):
    """fill rawi / radf / wasl / tasis / dakhil in a features dict (mutates and returns it)"""
    t = f["tail"]
    if not t:
        return f
    if mode == "before_madd" and f.get("end_madd") and len(t) >= 2:
        f["rawi"], f["wasl"] = t[-2], t[-1]
        body = t[:-1]
    else:
        f["rawi"], body = t[-1], t
    if len(body) >= 2 and body[-2] in {"ا", "و", "ي"}:
        f["radf"] = body[-2]
    if len(body) >= 3 and body[-3] == "ا" and body[-2] not in {"ا", "و", "ي"}:
        f["tasis"], f["dakhil"] = "ا", body[-2]
    if f["wasl"] == "ه" or (f["rawi"] == "ه" and f["end_madd"]):
        f["khuruj"] = f["tail"][-1] if f["end_madd"] else None
    return f


def key(f):
    return (f["rawi"], f["radf"], f["tasis"], f["state"] if f["wasl"] is None else "wasl")


def analyse_class(feats):
    """-> (reference key or None, agreement share, per-line "ok" / "rawi_differs" / "radf_differs" / "tasis_differs")"""
    ks = [key(f) for f in feats if f and f["rawi"]]
    if not ks:
        return None, 0.0, ["unknown"] * len(feats)
    ref, n = Counter(ks).most_common(1)[0]
    out = []
    for f in feats:
        if not f or not f["rawi"]:
            out.append("unknown")
        elif key(f) == ref:
            out.append("ok")
        elif f["rawi"] != ref[0]:
            out.append("rawi_differs")
        elif f["radf"] != ref[1]:
            out.append("radf_differs")
        else:
            out.append("tasis_differs")
    return ref, n / len(ks), out


def structure(verse_structure, sadr_share, ajuz_share):
    """poem rhyme structure from how consistent the classes are -> muhmala | madmouma | taghrouda | unclassified"""
    if verse_structure == "mashtour":
        return "taghrouda" if ajuz_share >= 0.75 else "unclassified"
    if ajuz_share >= 0.75 and sadr_share >= 0.75:
        return "madmouma"
    if ajuz_share >= 0.75 and sadr_share < 0.5:
        return "muhmala"
    return "unclassified"


def possible_dous(items):
    """items: [(bayt_no, class, rhyme word)] -> the set of (bayt_no, class) whose rhyme word recurs within 7 abyat in its class.
    Evidence for a human only (the meaning decides)."""
    out = set()
    by = {}
    for bayt, cls, w in items:
        by.setdefault((cls, w), []).append(bayt)
    for (cls, w), bs in by.items():
        bs = sorted(bs)
        for a, b in zip(bs, bs[1:]):
            if b - a <= 7 and w:
                out |= {(a, cls), (b, cls)}
    return out
