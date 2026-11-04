#!/usr/bin/env python3
"""
ds03_charmodel.py - a letter-level back-off model of the owner's marks, trained on her confirmed readings only (no outside data).
For every letter of a book word it predicts what she wrote on that letter: fatha / kasra / damma / sukūn / nothing, plus
"doubled" (two letters, first sākin) and "dropped" (the letter is not pronounced). It gives a draft for words the lexicon does
not know (owner decision 31 Oct 2026: learn from the corrections, fill test, she confirms afterwards). Pure Python.
Output is a DRAFT: it never touches the workbook by itself (see ds03_lexicon.write_test).
"""
import collections, difflib, re
from ds03_lexicon import align, book_words, sim, DI, load_lines, build, lookup, AUTO_N, AUTO_SHARE

FATHA, DAMMA, KASRA, SUKUN, SHADDA = "َ", "ُ", "ِ", "ْ", "ّ"
MARKS = set("ًٌٍَُِّْ")
EQUIV = {"ى": "ا", "ة": "ه", "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ؤ": "و", "ئ": "ي"}
LONG = set("اويى")
USE_PRINTED = True


def eq(c):
    return EQUIV.get(c, c)


def units(form):
    """'مَاْ' -> [('م','َ'), ('ا','ْ')]; a doubled letter's marks stay on its own copy"""
    out = []
    for ch in form:
        if ch in MARKS and out:
            out[-1][1] += ch
        elif ch not in MARKS:
            out.append([ch, ""])
    return [(a, b) for a, b in out]


def label_of(marks):
    m = marks.replace(SHADDA, "")
    for c, name in ((FATHA, "a"), (KASRA, "i"), (DAMMA, "u"), (SUKUN, "0")):
        if c in m:
            return name
    return "-"


def book_letters(word):
    """letters of the book word, shadda written as a flag"""
    out = []
    for ch in word:
        if ch == "ـ" or ch in "«»\"“”،؟,.:!؛;()-" or ch.isdigit():
            continue
        if ch == SHADDA and out:
            out[-1][1] = True
        elif ch in MARKS and out:
            out[-1][2] = label_of(ch)                       # a mark printed in the book text (sukūn, kasra ...)
        elif ch not in MARKS:
            out.append([ch, False, "-"])
    return out


def pairs_for(word, form):
    """-> list of (letter index in book word, label) or None when the alignment is not trustworthy"""
    bl = book_letters(word)
    fu = units(form)
    a = "".join(eq(b[0]) for b in bl)
    b = "".join(eq(c) for c, _ in fu)
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    labels = ["X"] * len(bl)
    for tag, i0, i1, j0, j1 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i1 - i0):
                i, j = i0 + k, j0 + k
                lab = label_of(fu[j][1])
                # doubled: the next form letter is the same letter and this one is sākin
                if j + 1 < len(fu) and eq(fu[j + 1][0]) == eq(fu[j][0]) and lab == "0" and (i + 1 >= len(bl) or eq(bl[i + 1][0]) != eq(fu[j][0]) or True) \
                        and not (i + 1 < len(bl) and eq(bl[i + 1][0]) == eq(bl[i][0])):
                    lab = "D" + label_of(fu[j + 1][1])
                labels[i] = lab
        elif tag == "delete":
            for i in range(i0, i1):
                labels[i] = "DROP"
        elif tag == "replace" and (i1 - i0) == (j1 - j0):
            for k in range(i1 - i0):
                labels[i0 + k] = label_of(fu[j0 + k][1])
        # insert / unequal replace: leave X (not trained)
    return bl, labels


def feats(bl, i, word_first, word_last):
    ls = ["^"] * 2 + [eq(b[0]) + ("ّ" if b[1] else "") for b in bl] + ["$"] * 2
    j = i + 2
    p2, p1, c, n1, n2 = ls[j - 2], ls[j - 1], ls[j], ls[j + 1], ls[j + 2]
    fromend = min(len(bl) - 1 - i, 3)
    pm = bl[i][2] if len(bl[i]) > 2 else "-"
    top = [("M", pm, c, min(i, 1), fromend == 0)] if (pm != "-" and USE_PRINTED) else []
    return top + [("5", p2, p1, c, n1, n2), ("4", p1, c, n1, n2), ("3", p1, c, n1), ("3e", c, n1, fromend), ("2", c, n1),
            ("1e", c, fromend), ("1p", c, min(i, 2)), ("0", c)]


class CharModel:
    def __init__(self):
        self.t = collections.defaultdict(collections.Counter)

    def train(self, lines, exclude_poems=(), weights=None):
        for hid, L in lines.items():
            if L["poem"] in exclude_poems:
                continue
            ow, rw = book_words(L["orig"]), L["reading"].split()
            raw = [w for w in L["orig"].split()]
            # book words keep their shadda here, so take them from the raw text
            rawb = []
            for w in raw:
                if book_words(w):
                    rawb.append("".join(ch for ch in w if ch != "\u0640"))
            if len(rawb) != len(ow):
                continue
            for i0, i1, j0, j1 in align(ow, rw):
                if i1 - i0 == 1 and j1 - j0 == 1 and sim(ow[i0], rw[j0]) >= 0.6:
                    bl, labels = pairs_for(rawb[i0], rw[j0])
                    for i, lab in enumerate(labels):
                        if lab != "X":
                            for f in feats(bl, i, i == 0, i == len(bl) - 1):
                                self.t[f][lab] += (weights or {}).get(L["poem"], 1)

    def predict(self, bl, i):
        for f in feats(bl, i, i == 0, i == len(bl) - 1):
            c = self.t.get(f)
            if c:
                n = sum(c.values())
                if n >= (2 if f[0] in ("5", "4") else 1):
                    return c.most_common(1)[0][0]
        return "a"

    def form(self, rawword):
        bl = book_letters(rawword)
        out = []
        for i, (ch, sh, _pm) in enumerate(bl):
            lab = self.predict(bl, i)
            c = ch
            if ch == "ة":
                c = "ه"
            if lab == "DROP" and i == 0 and ch in "وفبكس":
                lab = "i"                                    # a one-letter prefix is pronounced; only ا / ل of the article drop
            if lab == "DROP":
                continue
            if lab.startswith("D"):
                v = lab[1:]
                out.append(c + SUKUN + c + {"a": FATHA, "i": KASRA, "u": DAMMA, "0": SUKUN, "-": ""}[v])
            elif lab == "-" and (ch in LONG and i > 0):
                out.append(c + SUKUN)
            else:
                out.append(c + {"a": FATHA, "i": KASRA, "u": DAMMA, "0": SUKUN, "-": ""}[lab])
        s = "".join(out)
        # the letter before a madd alef carries fatha (a kasra / damma there is a slip of the model)
        us = [list(u) for u in units(s)]
        for k in range(1, len(us)):
            if us[k][0] == "ا" and SUKUN in us[k][1] and us[k - 1][0] not in LONG and (KASRA in us[k - 1][1] or DAMMA in us[k - 1][1]):
                us[k - 1][1] = FATHA
        s = "".join(c + m for c, m in us)
        # a letter must not stay unmarked (ruling 1): give it the most common label as fatha, madd letters sukūn
        res = []
        for ch2, mk in units(s):
            res.append(ch2 + (mk or (SUKUN if ch2 in LONG else FATHA)))
        return "".join(res)


def draft_line(orig, lex, model):
    """-> (reading, [(book word, form, source)]) : lexicon first, the letter model otherwise; a standalone و / ف joins the next word;
    a line never starts with a sākin (owner rule 31 Oct 2026): اِ is added."""
    from ds03_sync import split_shadda
    raw = [w for w in orig.split() if book_words(w)]
    ow = book_words(orig)
    if len(raw) != len(ow):
        raw = ow
    toks = []
    for i, w in enumerate(ow):
        r = lookup(lex, ow, i)
        if r and r[1] >= AUTO_N and r[2] >= AUTO_SHARE:
            toks.append((w, split_shadda(r[0]), "lexicon"))
        else:
            toks.append((w, model.form(raw[i]), "charmodel"))
    words, k = [], 0
    while k < len(toks):
        if toks[k][0] in ("و", "ف") and k + 1 < len(toks):
            words.append(toks[k][1] + toks[k + 1][1]); k += 2
        else:
            words.append(toks[k][1]); k += 1
    if words and len(units(words[0])) > 1 and SUKUN in units(words[0])[0][1]:
        words[0] = "اِ" + words[0]
    return " ".join(words), toks


def fill_test(model_name="lexicon-charmodel"):
    """Draft every EMPTY test `reading` (owner 31 Oct 2026: 'fill the test; I will confirm it myself afterwards') as a draft."""
    import csv, datetime, json, os, shutil
    import openpyxl
    from ds03_lexicon import WB, ROOT, OUT
    folder, base = os.path.split(WB)
    if os.path.exists(os.path.join(folder, "~$" + base)):
        raise SystemExit("Excel has the workbook open (lock file); close it first")
    lines = load_lines()
    lex, _ = build(lines)
    model = CharModel(); model.train(lines)
    bk = os.path.join(ROOT, "data", "backup", "ds03_workbook_before_test_fill_" + datetime.datetime.now().strftime("%Y%m%d_%H%M%S") + ".xlsx")
    shutil.copy(WB, bk)
    wb = openpyxl.load_workbook(WB)
    ws = wb["test"]
    h = {c.value: c.column for c in ws[1]}
    src_rows, flag_rows, done, kept = [], [], 0, 0
    for row in range(2, ws.max_row + 1):
        hid = ws.cell(row, h["hemistich_id"]).value
        if (ws.cell(row, h["reading"]).value or "").strip():
            kept += 1
            continue
        rd, toks = draft_line(ws.cell(row, h["original_text"]).value or "", lex, model)
        for col, val in (("reading", rd), ("reading_suggested", rd), ("prefilled", "yes"),
                         ("marks_source", f"llm-fewshot:{model_name}"), ("reading_status", "draft")):
            ws.cell(row, h[col]).value = val
        for i, (w, f, s) in enumerate(toks):
            src_rows.append([hid, i, w, f, s])
            if f.endswith("كْ"):
                flag_rows.append([hid, i, w, f, "final ك after fatha/kasra: owner has not ruled"])
        done += 1
    wb.save(WB)
    os.makedirs(OUT, exist_ok=True)
    for name, hdr, rows in (("sources_test_all.csv", ["hemistich_id", "token", "book_word", "form", "source"], src_rows),
                            ("flags_test_all.csv", ["hemistich_id", "token", "book_word", "form", "why"], flag_rows)):
        with open(os.path.join(OUT, name), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerow(hdr); w.writerows(rows)
    c = collections.Counter(r[4] for r in src_rows)
    print(f"test: {done} empty cells drafted, {kept} lines already filled and left alone; sources {dict(c)}; backup {bk}")


if __name__ == "__main__" and __import__("sys").argv[1:] == ["fill-test"]:
    fill_test()


# ---------------------------------------------------------------------------------- poem adaptation (owner 1 Nov 2026)
def end_pattern(corrected):
    """corrected: [(book text, reading)] of ONE half of one poem (all sadr or all ʿajuz) -> (book base suffix, reading unit suffix, mark on the
    letter before) shared by the final words of all of them, or None. The poem's rhyme as the owner wrote it."""
    if len(corrected) < 3:
        return None
    bases, forms = [], []
    for orig, rd in corrected:
        bw = book_words(orig)
        rw = rd.split()
        if not bw or not rw:
            return None
        bases.append(bw[-1]); forms.append(units(rw[-1]))
    k = 0
    while k < 6 and all(len(b) > k for b in bases) and len({eq(b[-1 - k]) for b in bases}) == 1:
        k += 1
    if k < 2:
        return None
    base_suffix = "".join(eq(c) for c in bases[0][-k:])
    n = 0
    while all(len(f) > n for f in forms) and len({tuple(f[-1 - n]) for f in forms}) == 1:
        n += 1
    if n < 2:
        return None
    suffix = forms[0][-n:]
    pre = {f[-n - 1][1] for f in forms if len(f) > n}
    return base_suffix, suffix, (pre.pop() if len(pre) == 1 else None)


def apply_end_pattern(draft, orig, pat):
    """re-write the rhyme word of a draft line so it ends the way the owner wrote the poem's rhyme"""
    base_suffix, suffix, pre = pat
    bw = book_words(orig)
    if not bw or "".join(eq(c) for c in bw[-1][-len(base_suffix):]) != base_suffix:
        return draft
    words = draft.split()
    us = units(words[-1])
    # cut before the letters that spell the suffix: the same letters, found from the end of the draft word
    want = [eq(c) for c in base_suffix]
    j, idx = len(us), []
    for c in reversed(want):
        j -= 1
        while j >= 0 and eq(us[j][0]) != c:
            j -= 1
        if j < 0:
            return draft
        idx.append(j)
    cut = min(idx)
    stem = [list(u) for u in us[:cut]]
    if stem and pre:
        stem[-1][1] = pre
    words[-1] = "".join(c + m for c, m in stem) + "".join(c + m for c, m in suffix)
    return " ".join(words)


def adapt_poem(poem, write=False, weight=15):
    """Owner 1 Nov 2026: she corrected several lines of a test poem; learn that poem's way of writing from those lines (heavy weight) plus
    everything else she has corrected, apply the rhyme she wrote, and re-draft ONLY the lines of that poem she has not touched
    (reading == reading_suggested, a model draft). A line she changed or confirmed is never rewritten."""
    import datetime, os, shutil
    import openpyxl
    from ds03_lexicon import WB, ROOT, load_test_corrected
    base = load_lines()
    tc = load_test_corrected()
    mine = {h: v for h, v in tc.items() if v["poem"] == poem}
    others = {h: v for h, v in tc.items() if v["poem"] != poem}
    train = {**base, **others, **mine}
    model = CharModel(); model.train(train); model.train(mine, weights={poem: weight})
    lex, _ = build(train); build(mine, weights={poem: weight}, lex=lex)
    pats = {half: end_pattern([(v["orig"], v["reading"]) for h, v in mine.items() if h[-1] == half]) for half in "SA"}
    wb = openpyxl.load_workbook(WB)
    ws = wb["test"]
    hd = {c.value: c.column for c in ws[1]}
    changes = []
    for row in range(2, ws.max_row + 1):
        hid = ws.cell(row, hd["hemistich_id"]).value
        if not hid.startswith(poem + "_"):
            continue
        rd, sg = (ws.cell(row, hd["reading"]).value or ""), (ws.cell(row, hd["reading_suggested"]).value or "")
        ms = str(ws.cell(row, hd["marks_source"]).value or "")
        if not ms.startswith("llm") or rd != sg or ws.cell(row, hd["reading_status"]).value == "confirmed":
            continue                                             # hers (changed or confirmed), or Bu Nasser's
        orig = ws.cell(row, hd["original_text"]).value
        new, _toks = draft_line(orig, lex, model)
        if pats[hid[-1]]:
            new = apply_end_pattern(new, orig, pats[hid[-1]])
        changes.append((hid, rd, new))
        if write:
            for col, val in (("reading", new), ("reading_suggested", new), ("prefilled", "yes"),
                             ("marks_source", "llm-fewshot:lexicon-charmodel+poem-adapt"), ("reading_status", "draft")):
                ws.cell(row, hd[col]).value = val
    if write:
        folder, name = os.path.split(WB)
        if os.path.exists(os.path.join(folder, "~$" + name)):
            raise SystemExit("Excel has the workbook open (lock file); close it first")
        shutil.copy(WB, os.path.join(ROOT, "data", "backup", f"ds03_workbook_before_adapt_{poem}_{datetime.datetime.now():%Y%m%d_%H%M%S}.xlsx"))
        wb.save(WB)
    return changes, pats


if __name__ == "__main__" and __import__("sys").argv[1:2] == ["adapt"]:
    ch, pats = adapt_poem(__import__("sys").argv[2], write="--write" in __import__("sys").argv)
    print("rhyme patterns:", {k: (p[0], "".join(c + m for c, m in p[1])) if p else None for k, p in pats.items()})
    print(len(ch), "untouched draft lines re-drafted" + (" (written)" if "--write" in __import__("sys").argv else " (dry run)"))
    for hid, old, new in ch:
        print(hid, "|", old, "->", new)
