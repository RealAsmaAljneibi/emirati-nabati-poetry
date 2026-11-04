"""
letter_states.py - a reading (the shatr in Emirati phonetic writing, L3) -> the pronounced letters with their state.
Owner ruling 1 (30 Oct 2026) and v3 §4: an unmarked letter in an OWNER reading is not pronounced and is dropped (and
recorded); madd letters after a short vowel stay madd. In a full Bu Nasser reading (source "expert") an unmarked
consonant is sakin. shaddah and tanwin expand as in v3 §4. This module never edits a reading.
Indices refer to the reading after NFC normalisation, the same text pipeline/ds03_states.py indexes.
"""
import unicodedata

HIDDEN_ALIF_MAP = {
    "هَذَا": "هَاذَا", "هَذِي": "هَاذِي", "هَذِهِ": "هَاذِهِ", "ذَلِكَ": "ذَالِكَ", "لَكِنْ": "لَاكِنْ",
    "لَكِنَّ": "لَاكِنَّ", "اللَّه": "اللَّاه", "الرَّحْمَن": "الرَّحْمَان",
}
FATHA, DAMMA, KASRA = "َ", "ُ", "ِ"
SHORT_VOWELS = {FATHA, DAMMA, KASRA}
TANWIN_MAP = {"ً": FATHA + "نْ", "ٌ": DAMMA + "نْ", "ٍ": KASRA + "نْ"}
SUKUN, SHADDA, MADDA = "ْ", "ّ", "آ"
MADD_LETTERS = {"ا", "و", "ي", "ى"}
IGNORED = {"ـ"} | set("\"“”„‟«»‹›'‘’")
ALIF, LAM, WAW = "ا", "ل", "و"


def _replace_tracked(chars, old, new):
    text, out, i = "".join(c for c, _ in chars), [], 0
    while i < len(chars):
        if text.startswith(old, i):
            idx = chars[i][1]
            out += [(c, idx) for c in new]
            i += len(old)
        else:
            out.append(chars[i])
            i += 1
    return out


def pronounced(reading, source="owner"):
    """-> (symbols, dropped). symbols: [{"letter", "state" "/"|"0", "idx" index in the reading, "word" word number}].
    dropped: [{"index", "char", "reason"}] - letters written but not pronounced."""
    chars = [(c, i) for i, c in enumerate(unicodedata.normalize("NFC", reading or "")) if c not in IGNORED]
    for k, v in HIDDEN_ALIF_MAP.items():
        chars = _replace_tracked(chars, k, v)
    chars = _replace_tracked(chars, MADDA, "أ" + FATHA + ALIF)
    for tanwin, rep in TANWIN_MAP.items():
        chars = _replace_tracked(chars, tanwin, rep)
    tokens = []
    for ch, idx in chars:
        if ch.isspace():
            tokens.append([" ", "", idx])
        elif ch in SHORT_VOWELS or ch in (SUKUN, SHADDA):
            if tokens:
                tokens[-1][1] += ch
        else:
            tokens.append([ch, "", idx])
    expanded = []
    for base, diacs, idx in tokens:
        if SHADDA in diacs:
            expanded.append((base, SUKUN, idx))
            expanded.append((base, "".join(d for d in diacs if d != SHADDA), idx))
        else:
            expanded.append((base, diacs, idx))
    out, dropped, word, n = [], [], 0, len(expanded)
    for i, (base, diacs, idx) in enumerate(expanded):
        if base == " ":
            if out and out[-1]["word"] == word:
                word += 1
            continue
        sym = lambda state: out.append({"letter": base, "state": state, "idx": idx, "word": word})
        if base == ALIF and not diacs and out and (out[-1]["letter"], out[-1]["state"]) == (WAW, "0") \
                and (i + 1 == n or expanded[i + 1][0] == " "):
            dropped.append({"index": idx, "char": base, "reason": "silent_alif_after_waw"})
        elif base in {ALIF, LAM} and not diacs and out:
            if base == LAM:
                dropped.append({"index": idx, "char": base, "reason": "unmarked_lam"})
            elif i > 0 and expanded[i - 1][0] == " ":
                dropped.append({"index": idx, "char": base, "reason": "hamzat_wasl"})
            elif out[-1]["state"] == "/":
                sym("0")
            else:
                dropped.append({"index": idx, "char": base, "reason": "unmarked"})
        elif any(v in diacs for v in SHORT_VOWELS):
            sym("/")
        elif SUKUN in diacs:
            if (len(out) >= 2 and out[-1]["state"] == "0" and out[-1]["letter"] in MADD_LETTERS
                    and i >= 2 and expanded[i - 1][0] == " "):
                gone = out.pop()
                dropped.append({"index": gone["idx"], "char": gone["letter"], "reason": "long_vowel_before_sakin"})
            sym("0")
        elif base in MADD_LETTERS and out and out[-1]["state"] == "/":
            sym("0")
        elif source == "expert" and base not in MADD_LETTERS:
            sym("0")
        else:
            dropped.append({"index": idx, "char": base, "reason": "unmarked"})
    return out, dropped
