#!/usr/bin/env python3
"""
ds03_states.py - turn the owner's phonetic READING of a hemistich into letter states, and align it to
the book's ORTHOGRAPHY (original_text).

Two text layers (ADR-0003):
  original_text  الكتابة الإملائية  - the book as printed; never edited here.
  reading        الكتابة الصوتية    - the hemistich written as it is recited in connected speech (الدرج):
                 letters that are not pronounced are left out, pronounced sounds the spelling lacks are
                 written in, and every pronounced letter carries its diacritic (sukūn written explicitly).

From the reading this script derives, with no dialect knowledge of its own:
  states   one symbol per pronounced unit: '1' mutaḥarrik, '0' sākin, '?' cannot tell (reading incomplete)
  edits    where the reading departs from the orthography, as character spans in original_text:
           drop (written, not pronounced) / add (pronounced, not written) / change
  check    empty | ok | incomplete | invalid

The encoding of written marks into states is the standard Khalīlī convention (ENCODING below). Which
dialect readings are correct is NOT decided here: that is the owner's typing plus Bu Nasser's rulings.
Usage:
  python ds03_states.py --xlsx data/manual/DS03_readings.xlsx        # fill states/check/edits, export JSONL
"""
import argparse, datetime, difflib, glob, json, os, re, shutil, unicodedata

FATHA, DAMMA, KASRA = "\u064E", "\u064F", "\u0650"
TANWEEN = {"\u064B", "\u064C", "\u064D"}
SUKUN, SHADDA, DAGGER_ALIF = "\u0652", "\u0651", "\u0670"
HAMZA_MARKS = {"\u0653", "\u0654", "\u0655"}          # maddah / hamza above / below as combining marks
VOWELS = {FATHA, DAMMA, KASRA}
MARKS = VOWELS | TANWEEN | {SUKUN, SHADDA, DAGGER_ALIF} | HAMZA_MARKS
LETTERS = set(chr(c) for c in range(0x0621, 0x064B)) - {"\u0640"} | {"\u0671", "\u0686", "\u06AF", "\u06A4", "\u06CC", "\u06A9"}
TATWEEL = "\u0640"

# ENCODING (Khalīlī convention; TODO(expert): confirm the three marked lines for Nabati recitation)
#   letter + fatha/damma/kasra      -> 1
#   letter + sukūn                  -> 0
#   letter + shadda + vowel         -> 0 1   (doubled: first sākin, second mutaḥarrik)
#   letter + tanween                -> 1 0   (the nūn is pronounced sākin)            TODO(expert)
#   ا after fatha / و after damma / ي ى after kasra, unmarked -> 0 (long vowel)
#   ى after fatha, unmarked          -> 0 (long vowel)
#   آ unmarked                       -> 1 0   (hamza + long ā)                         TODO(expert)
#   dagger alif (ٰ) on a letter      -> adds 0 after the letter (long ā)              TODO(expert)
#   any other unmarked letter        -> ?    (the owner must mark it)
LONG_AFTER = {"\u0627": {FATHA}, "\u0649": {FATHA, KASRA}, "\u0648": {DAMMA}, "\u064A": {KASRA}, "\u06CC": {KASRA}}

_EQ = str.maketrans({"\u0623": "\u0627", "\u0625": "\u0627", "\u0622": "\u0627", "\u0671": "\u0627",
                     "\u0649": "\u064A", "\u06CC": "\u064A", "\u0629": "\u0647", "\u0624": "\u0621",
                     "\u0626": "\u0621", "\u06A9": "\u0643"})


def units(text):
    """reading -> [(letter, frozenset(marks), char_index)]; raises ValueError on stray characters."""
    out, bad = [], []
    for i, ch in enumerate(unicodedata.normalize("NFC", text or "")):
        if ch in LETTERS:
            out.append([ch, set(), i])
        elif ch in MARKS:
            if not out:
                bad.append(ch)
            else:
                out[-1][1].add(ch)
        elif ch.isspace() or ch == TATWEEL:
            continue
        else:
            bad.append(ch)
    if bad:
        raise ValueError("characters that are neither Arabic letters nor diacritics: " + " ".join(sorted(set(bad))))
    return [(l, frozenset(m), i) for l, m, i in out]


def letter_states(reading):
    """-> list of (state, letter_index_in_units). Pure function of the written marks (ENCODING)."""
    us, out, prev_vowel = units(reading), [], None
    for k, (l, m, _) in enumerate(us):
        vowel = m & VOWELS
        if SHADDA in m:
            out += [("0", k), ("1" if vowel or m & TANWEEN else "?", k)]
            if m & TANWEEN:
                out.append(("0", k))
        elif m & TANWEEN:
            out += [("1", k), ("0", k)]
        elif vowel:
            out.append(("1", k))
        elif SUKUN in m:
            out.append(("0", k))
        elif l == "\u0622":
            out += [("1", k), ("0", k)]
        elif l in LONG_AFTER and prev_vowel and prev_vowel & LONG_AFTER[l]:
            out.append(("0", k))
        else:
            out.append(("?", k))
        if DAGGER_ALIF in m:
            out.append(("0", k))
        prev_vowel = vowel if (vowel and DAGGER_ALIF not in m) else None
    return out


def skeleton(text):
    """letters only, with their char offsets in text (diacritics, tatweel, spaces, punctuation removed)."""
    return [(ch, i) for i, ch in enumerate(text or "") if ch in LETTERS]


def align(original, reading):
    """edits where the reading departs from the orthography; spans are [start, end) in original_text."""
    o, r = skeleton(original), skeleton(unicodedata.normalize("NFC", reading or ""))
    sm = difflib.SequenceMatcher(None, [c.translate(_EQ) for c, _ in o], [c.translate(_EQ) for c, _ in r], autojunk=False)
    edits = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        start = o[i1][1] if i1 < len(o) else len(original or "")
        end = o[i2 - 1][1] + 1 if i2 > i1 else start
        op = {"delete": "drop", "insert": "add", "replace": "change"}[tag]
        edits.append({"op": op, "span": [start, end], "written": "".join(c for c, _ in o[i1:i2]),
                      "spoken": "".join(c for c, _ in r[j1:j2])})
    return edits


def analyse(original, reading):
    if not (reading or "").strip():
        return {"check": "empty", "states": "", "edits": []}
    try:
        st = "".join(s for s, _ in letter_states(reading))
    except ValueError as e:
        return {"check": "invalid", "states": "", "edits": [], "error": str(e)}
    return {"check": "incomplete" if "?" in st else "ok", "states": st, "edits": align(original, reading)}


def word_pairs(original, reading):
    """(written_word, spoken_word) pairs where they differ; only when word counts match (else elision
    across words makes a word-by-word pairing unsafe)."""
    ow, rw = (original or "").split(), (reading or "").split()
    if len(ow) != len(rw):
        return []
    strip = lambda w: "".join(c for c in w if c in LETTERS)
    return [(a, b) for a, b in zip(ow, rw) if strip(a).translate(_EQ) != strip(b).translate(_EQ)]


# ---------------------------------------------------------------- workbook round-trip
SHEETS = ("val", "test")
WRITE_COLS = ("states", "check", "edits")


def run(xlsx, jsonl, lexicon):
    from openpyxl import load_workbook
    lock = os.path.join(os.path.dirname(xlsx), "~$" + os.path.basename(xlsx))
    if os.path.exists(lock):
        raise SystemExit(f"{xlsx} is open in Excel (lock file {lock}). Save and close it, then run again.")
    os.makedirs("data/manual/backup", exist_ok=True)
    shutil.copy2(xlsx, f"data/manual/backup/{os.path.basename(xlsx)[:-5]}_{datetime.datetime.now():%Y%m%d_%H%M%S}.xlsx")
    wb = load_workbook(xlsx)
    rows, tally, pairs = [], {}, {}
    for sheet in SHEETS:
        ws = wb[sheet]
        head = [c.value for c in ws[1]]
        col = {h: k for k, h in enumerate(head)}
        for r in ws.iter_rows(min_row=2):
            v = {h: r[k].value for h, k in col.items()}
            if not v.get("hemistich_id"):
                continue
            a = analyse(v["original_text"], v["reading"])
            r[col["states"]].value = a["states"] or None
            r[col["check"]].value = a["check"] + (f": {a['error']}" if a.get("error") else "")
            r[col["edits"]].value = json.dumps(a["edits"], ensure_ascii=False) if a["edits"] else None
            tally[(sheet, a["check"])] = tally.get((sheet, a["check"]), 0) + 1
            if a["check"] == "ok":
                rows.append({"hemistich_id": v["hemistich_id"], "poem_id": v["poem_id"], "split": sheet,
                             "bayt_no": v["bayt_no"], "position": v["position"],
                             "original_text": v["original_text"], "reading": v["reading"], "states": a["states"],
                             "edits": a["edits"], "disputed": bool(v.get("disputed")),
                             "expert_note": v.get("expert_note")})
                for w, s in word_pairs(v["original_text"], v["reading"]):
                    pairs.setdefault((w, s), []).append(v["hemistich_id"])
    wb.save(xlsx)
    os.makedirs(os.path.dirname(jsonl), exist_ok=True)
    with open(jsonl, "w", encoding="utf-8") as f:
        for x in rows:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    import csv
    with open(lexicon, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["written", "spoken", "n", "hemistich_ids", "status"])
        for (a, b), ids in sorted(pairs.items(), key=lambda kv: -len(kv[1])):
            w.writerow([a, b, len(ids), " ".join(ids[:10]), "proposed - TODO(expert)"])
    for k in sorted(tally):
        print(f"{k[0]:5} {k[1]:11} {tally[k]}")
    print(f"exported {len(rows)} complete hemistichs -> {jsonl}; {len(pairs)} written/spoken word pairs -> {lexicon}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--xlsx", default="data/manual/DS03_readings.xlsx")
    ap.add_argument("--jsonl", default="data/processed/DS03_readings.jsonl")
    ap.add_argument("--lexicon", default="data/processed/DS03_lexicon_candidates.csv")
    a = ap.parse_args()
    run(a.xlsx, a.jsonl, a.lexicon)
