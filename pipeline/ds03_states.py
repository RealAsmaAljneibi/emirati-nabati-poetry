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
  python ds03_states.py --xlsx data/ds03/owner/prosodic_emirati_pronunciation.xlsx        # fill states/check/edits, export JSONL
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
#   ا و ي ى (and ی), unmarked       -> 0 (sākin by default, owner 29 Oct 2026: long vowel or sākin consonant;
#                                          a sukūn on them is optional and gives the same state)
#   آ unmarked                       -> 1 0   (hamza + long ā)                         TODO(expert)
#   dagger alif (ٰ) on a letter      -> adds 0 after the letter (long ā)              TODO(expert)
#   the last letter of a word, unmarked -> 0 (a final consonant is sākin by default in the Emirati dialect,
#                                          owner 29 Oct 2026; a sukūn on it is optional)
#   any other unmarked letter        -> ?    (the owner must mark it)
SAKIN_BY_DEFAULT = {"\u0627", "\u0649", "\u0648", "\u064A", "\u06CC"}      # ا ى و ي ی: unmarked = sākin
QUOTES = set("\"\u201C\u201D\u201E\u201F\u00AB\u00BB\u2039\u203A'\u2018\u2019")    # names keep quotation marks: ignored like spaces

_EQ_BASE = {"\u0623": "\u0627", "\u0625": "\u0627", "\u0622": "\u0627", "\u0671": "\u0627",
            "\u0629": "\u0647", "\u0624": "\u0621", "\u0626": "\u0621", "\u06A9": "\u0643"}
# ى is written ا as it is pronounced (حَتَّا، عَلَا) but may also stand for ي: the alignment is tried both ways and the
# one with fewer edits wins (a single class would merge ا and ي)
_EQ_AS_ALIF = str.maketrans({**_EQ_BASE, "\u0649": "\u0627", "\u06CC": "\u064A"})
_EQ_AS_YA = str.maketrans({**_EQ_BASE, "\u0649": "\u064A", "\u06CC": "\u064A"})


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
        elif ch.isspace() or ch == TATWEEL or ch in QUOTES:
            continue
        else:
            bad.append(ch)
    if bad:
        raise ValueError("characters that are neither Arabic letters nor diacritics: " + " ".join(sorted(set(bad))))
    return [(l, frozenset(m), i) for l, m, i in out]


def word_final_indices(text):
    """char indices (as in units()) of the last letter of each word; a space ends a word, quotation marks do not."""
    final, last = set(), None
    for i, ch in enumerate(unicodedata.normalize("NFC", text or "")):
        if ch in LETTERS:
            last = i
        elif ch.isspace() and last is not None:
            final.add(last)
            last = None
    if last is not None:
        final.add(last)
    return final


EXPERT_COPY = "bu-nasser-marks"      # marks_source of a `reading` that is still exactly Bu Nasser's text (owner ruling, 31 Oct 2026)
UNMARKED_EXPERT = "u"                # state of a letter Bu Nasser left unmarked: kept, never dropped; its / or 0 is decided after 3 Nov


def letter_states(reading, unmarked="?"):
    """-> list of (state, letter_index_in_units). Pure function of the written marks (ENCODING).
    `unmarked` is the symbol of a letter with no mark that is not sākin by default: "?" (the owner must mark it) or, for
    Bu Nasser's own text, UNMARKED_EXPERT."""
    us, out, final = units(reading), [], word_final_indices(reading)
    for k, (l, m, ci) in enumerate(us):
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
        elif l in SAKIN_BY_DEFAULT or ci in final:
            out.append(("0", k))
        else:
            out.append((unmarked, k))
        if DAGGER_ALIF in m:
            out.append(("0", k))
    return out


def skeleton(text):
    """letters only, with their char offsets in text (diacritics, tatweel, spaces, punctuation removed)."""
    return [(ch, i) for i, ch in enumerate(text or "") if ch in LETTERS]


def _align_with(o, r, original, eq):
    sm = difflib.SequenceMatcher(None, [c.translate(eq) for c, _ in o], [c.translate(eq) for c, _ in r], autojunk=False)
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


def align(original, reading):
    """edits where the reading departs from the orthography; spans are [start, end) in original_text.
    Quotation marks, spaces, tatweel and diacritics are not letters and never count."""
    o, r = skeleton(original), skeleton(unicodedata.normalize("NFC", reading or ""))
    as_alif, as_ya = (_align_with(o, r, original, eq) for eq in (_EQ_AS_ALIF, _EQ_AS_YA))
    return as_alif if len(as_alif) < len(as_ya) else as_ya


def analyse(original, reading, expert=False):
    """expert=True: the reading is Bu Nasser's own text; a letter he left unmarked gets the state UNMARKED_EXPERT and the
    check is `unmarked_expert` (a flag, not an error: his text is correct unless the owner changes it)."""
    if not (reading or "").strip():
        return {"check": "empty", "states": "", "edits": []}
    try:
        st = "".join(s for s, _ in letter_states(reading, UNMARKED_EXPERT if expert else "?"))
    except ValueError as e:
        return {"check": "invalid", "states": "", "edits": [], "error": str(e)}
    check = "unmarked_expert" if UNMARKED_EXPERT in st else "incomplete" if "?" in st else "ok"
    return {"check": check, "states": st, "edits": align(original, reading)}


def word_pairs(original, reading):
    """(written_word, spoken_word) pairs where they differ; only when word counts match (else elision
    across words makes a word-by-word pairing unsafe)."""
    ow, rw = (original or "").split(), (reading or "").split()
    if len(ow) != len(rw):
        return []
    strip = lambda w: "".join(c for c in w if c in LETTERS)
    same = lambda a, b: any(strip(a).translate(eq) == strip(b).translate(eq) for eq in (_EQ_AS_ALIF, _EQ_AS_YA))
    return [(a, b) for a, b in zip(ow, rw) if not same(a, b)]


# ---------------------------------------------------------------- workbook round-trip
SHEETS = ("val", "test", "train")          # train: drafts and few-shot checks, never exported as gold
GOLD_SHEETS = ("val", "test")
WRITE_COLS = ("states", "check", "edits")


def run(xlsx, jsonl, lexicon):
    from openpyxl import load_workbook
    lock = os.path.join(os.path.dirname(xlsx), "~$" + os.path.basename(xlsx))
    if os.path.exists(lock):
        raise SystemExit(f"{xlsx} is open in Excel (lock file {lock}). Save and close it, then run again.")
    os.makedirs("data/backup", exist_ok=True)
    shutil.copy2(xlsx, f"data/backup/{os.path.basename(xlsx)[:-5]}_{datetime.datetime.now():%Y%m%d_%H%M%S}.xlsx")
    wb = load_workbook(xlsx)
    rows, tally, pairs = [], {}, {}
    for sheet in SHEETS:
        if sheet not in wb.sheetnames:
            continue
        ws = wb[sheet]
        head = [c.value for c in ws[1]]
        col = {h: k for k, h in enumerate(head)}
        for r in ws.iter_rows(min_row=2):
            v = {h: r[k].value for h, k in col.items()}
            if not v.get("hemistich_id"):
                continue
            expert = (v.get("marks_source") or "").strip() == EXPERT_COPY and (v.get("reading") or "").strip() == (v.get("reading_expert") or "").strip()
            a = analyse(v["original_text"], v["reading"], expert)
            r[col["states"]].value = a["states"] or None
            r[col["check"]].value = a["check"] + (f": {a['error']}" if a.get("error") else "")
            r[col["edits"]].value = json.dumps(a["edits"], ensure_ascii=False) if a["edits"] else None
            tally[(sheet, a["check"])] = tally.get((sheet, a["check"]), 0) + 1
            if a["check"] == "ok" and sheet in GOLD_SHEETS:
                rows.append({"hemistich_id": v["hemistich_id"], "poem_id": v["poem_id"], "split": sheet,
                             "bayt_no": v["bayt_no"], "position": v["position"],
                             "original_text": v["original_text"], "reading": v["reading"], "states": a["states"],
                             "edits": a["edits"], "disputed": bool(v.get("disputed")),
                             "expert_note": v.get("expert_note")})
                for w, s in word_pairs(v["original_text"], v["reading"]):
                    pairs.setdefault((w, s), []).append(v["hemistich_id"])
    wb.save(xlsx)
    if jsonl:                                  # the old flat export; DS03 tables are written by ds03_sync.py now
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
    print(f"{len(rows)} complete hemistichs; {len(pairs)} written/spoken word pairs -> {lexicon}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--xlsx", default="data/ds03/owner/prosodic_emirati_pronunciation.xlsx")
    ap.add_argument("--jsonl", default="")
    ap.add_argument("--lexicon", default="data/ds03/tables/DS03_lexicon_candidates.csv")
    a = ap.parse_args()
    run(a.xlsx, a.jsonl, a.lexicon)
