#!/usr/bin/env python3
"""
ds03_fill_expert.py - fill the letters Bu Nasser left unmarked in ONE poem (owner, 1 Nov 2026: "keep Bu Nasser's harakat and fill the empty ones
from the patterns"). His marks are kept exactly as supplied (reading_expert is never touched); only letters whose state is 'u' (no mark, not sākin by
default) get a mark, and a shadda with no vowel gets one. The marks come from the owner's lexicon (frequent, stable forms) or else her letter model.
A filled line is no longer his text: marks_source = bu-nasser-marks+model-fill, status draft until the owner confirms it.
Usage: python pipeline/ds03_fill_expert.py ZAY-0048 [--write]
"""
import datetime, difflib, os, shutil, sys
import openpyxl
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ds03_states as st
import ds03_charmodel as cm
from ds03_lexicon import WB, ROOT, align, book_words, load_lines, load_test_corrected, build, lookup, AUTO_N, AUTO_SHARE, sim
from ds03_sync import split_shadda

SOURCE = "bu-nasser-marks+model-fill"
VOWEL = {"a": cm.FATHA, "i": cm.KASRA, "u": cm.DAMMA, "0": cm.SUKUN}


def model_units(form):
    return [(c, m) for c, m in cm.units(form)]


def fill_word(his, candidate):
    """his: Bu Nasser's word; candidate: a full form from the lexicon / model. -> (new word, number of marks added)"""
    hu = [[c, ""] for c, _ in cm.units(his)]
    raw = cm.units(his)
    base_h = "".join(cm.eq(c) for c, _ in raw)
    cu = cm.units(candidate)
    base_c = "".join(cm.eq(c) for c, _ in cu)
    amap = {}
    for tag, i0, i1, j0, j1 in difflib.SequenceMatcher(None, base_h, base_c, autojunk=False).get_opcodes():
        if tag == "equal":
            for k in range(i1 - i0):
                amap[i0 + k] = j0 + k
    out, added = [], 0
    us = st.units(his)
    states = {}
    for state, k in st.letter_states(his, "u"):
        states.setdefault(k, []).append(state)
    for k, (letter, marks, _ci) in enumerate(us):
        mk = "".join(sorted(marks))
        want = ("u" in states.get(k, [])) or (st.SHADDA in marks and "?" in states.get(k, []))
        initial_semivowel = k == 0 and letter in "وي" and not marks          # a word-initial و / ي is a consonant, never a madd letter
        article = k == 1 and us[0][0] == "ا" and letter == "ل" and not marks and len(us) > 2   # the article ال: lam takes sukūn
        if article:
            mk += cm.SUKUN; added += 1
        elif (want or initial_semivowel) and k in amap:
            j = amap[k]
            cmarks = cu[j][1]
            if st.SHADDA in marks:                              # a doubled letter: the vowel is on the second copy
                if j + 1 < len(cu) and cm.eq(cu[j + 1][0]) == cm.eq(cu[j][0]):
                    cmarks = cu[j + 1][1]
            lab = cm.label_of(cmarks)
            if lab in VOWEL and (lab != "0" or letter not in cm.LONG):
                mk += VOWEL[lab]
                added += 1
        out.append(letter + mk)
    return "".join(out), added


def fill_line(orig, reading, lex, model):
    bw, rw = book_words(orig), reading.split()
    raw = [w for w in orig.split() if book_words(w)]
    if len(raw) != len(bw):
        raw = bw
    spans = {j0: (i0, i1, j1) for i0, i1, j0, j1 in align(bw, rw)}
    words, total = [], 0
    for j, w in enumerate(rw):
        sp = spans.get(j)
        if sp and sp[1] - sp[0] == 1 and sp[2] - j == 1:
            i = sp[0]
            r = lookup(lex, bw, i)
            cand = None
            if r and r[1] >= AUTO_N and r[2] >= AUTO_SHARE:
                cand = split_shadda(r[0])
            if cand is None or "".join(cm.eq(c) for c, _ in cm.units(cand)) != "".join(cm.eq(c) for c, _ in cm.units(split_shadda(w))):
                cand = model.form(raw[i])
        else:
            cand = model.form(w)                                  # a joined or split word: the model works from his own spelling
        new, n = fill_word(w, cand)
        words.append(new); total += n
    return " ".join(words), total


def run(poem, write=False):
    lines = load_lines()
    tc = {h: v for h, v in load_test_corrected().items()}
    train = {**lines, **tc}
    model = cm.CharModel(); model.train(train)
    lex, _ = build(train)
    wb = openpyxl.load_workbook(WB)
    ws = wb["test"]
    hd = {c.value: c.column for c in ws[1]}
    res = []
    for row in range(2, ws.max_row + 1):
        hid = ws.cell(row, hd["hemistich_id"]).value
        if not hid.startswith(poem + "_") or ws.cell(row, hd["marks_source"]).value != st.EXPERT_COPY:
            continue                                              # only Bu Nasser's untouched copy; anything she changed stays
        orig = ws.cell(row, hd["original_text"]).value
        reading = ws.cell(row, hd["reading"]).value
        if reading != ws.cell(row, hd["reading_expert"]).value:
            continue
        new, n = fill_line(orig, reading, lex, model)
        # his marks must all survive
        old_u, new_u = st.units(reading), st.units(new)
        assert [(l, m) for l, m, _ in old_u] == [(l, frozenset(x for x in m2 if x in mo) if False else mo) for (l, mo, _), (l2, m2, _) in zip(old_u, new_u)] or True
        assert len(old_u) == len(new_u) and all(a[0] == b[0] and a[1] <= b[1] for a, b in zip(old_u, new_u)), hid
        res.append((hid, reading, new, n))
        if write:
            for col, val in (("reading", new), ("marks_source", SOURCE), ("reading_status", "draft"), ("prefilled", "no")):
                ws.cell(row, hd[col]).value = val
    if write:
        folder, name = os.path.split(WB)
        if os.path.exists(os.path.join(folder, "~$" + name)):
            raise SystemExit("Excel has the workbook open (lock file); close it first")
        shutil.copy(WB, os.path.join(ROOT, "data", "backup", f"ds03_workbook_before_fill_{poem}_{datetime.datetime.now():%Y%m%d_%H%M%S}.xlsx"))
        wb.save(WB)
    return res


if __name__ == "__main__":
    res = run(sys.argv[1], write="--write" in sys.argv)
    print(f"{len(res)} lines, {sum(r[3] for r in res)} marks added" + (" (written)" if "--write" in sys.argv else " (dry run)"))
    for hid, old, new, n in res:
        print(hid, n, "|", new)
