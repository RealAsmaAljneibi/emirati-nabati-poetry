#!/usr/bin/env python3
"""
text_fixes.py - the owner's corrections of the book text (missing letters in the printed or extracted words), listed in
src/emirati_poetry/config/text_corrections.tsv: one WORD per row (hemistich_id, old word, new word, reason), never a line.

The owner (30 Oct 2026) asked for the corrections to be made in the corpus as well as noted in column H (owner_note) of the
pronunciation workbook. They are applied to DS01 (hemistichs original_text and normalised_text, the poem's raw_text) and to
the `original_text` column of the pronunciation workbook, so the two stay equal. This is the ONLY writer of original_text
besides `make extract`, which calls apply_workbook() too, so a re-extraction keeps the corrections.

A row is applied when the old word occurs exactly once in the line; a row whose new word is already there is skipped
(idempotent); anything else stops with a message. Every change is logged in the sheet manual_applied of DS01.

Usage: python pipeline/text_fixes.py [--ds01 data/ds01/DS01_poems.xlsx] [--workbook data/ds03/owner/prosodic_emirati_pronunciation.xlsx]
       (close Excel first; a file with a lock file is skipped and reported)
"""
import argparse, os, shutil, datetime, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TSV = os.path.join(HERE, "..", "src", "emirati_poetry", "config", "text_corrections.tsv")


def load_fixes(path=TSV):
    out = []
    for line in open(path, encoding="utf-8"):
        if line.strip() and not line.startswith("#"):
            hid, old, new, why = (line.rstrip("\n").split("\t") + [""])[:4]
            out.append((hid, old, new, why))
    return out


def fix_text(text, old, new):
    """-> (new text, 'applied' | 'already' | 'missing' | 'ambiguous')"""
    toks = (text or "").split(" ")
    if toks.count(old) == 1:                                     # a whole word: a short word must not match inside another one
        toks[toks.index(old)] = new
        return " ".join(toks), "applied"
    if new in toks:                                              # also when the new word only extends the old one (بايساد -> بايسادي)
        return text, "already"
    n = (text or "").count(old)
    if n == 1:
        return text.replace(old, new), "applied"
    if n == 0:
        return text, "already" if new in (text or "") else "missing"
    return text, "ambiguous"


def fix_raw(raw, before, after, old, new):
    """The poem's raw_text: the change is made inside this hemistich's own text when that text occurs once in the poem, so a word
    that also occurs in another line of the poem (10 Nov 2026: the same word fixed in two lines) is not ambiguous. -> (text, status)"""
    if before and (raw or "").count(before) == 1:
        return raw.replace(before, after), "applied"
    return fix_text(raw, old, new)


MOVE = "@moveto:"


def move_word(src, dst, word):
    """A word printed in the wrong hemistich: it stays in the text order, so it leaves the start (or end) of `src` and goes to the end
    (or start) of the neighbouring hemistich `dst`. -> (src, dst, 'applied' | 'already')"""
    src, dst = src or "", dst or ""
    parts = src.split()
    if word in parts and parts.count(word) == 1:
        if parts[0] == word:
            return " ".join(parts[1:]), (dst.rstrip() + " " + word), "applied"
        if parts[-1] == word:
            return " ".join(parts[:-1]), (word + " " + dst.lstrip()), "applied"
        sys.exit(f"move: {word!r} is neither first nor last in the source hemistich")
    if word not in parts and (dst.split()[-1:] == [word] or dst.split()[:1] == [word]):
        return src, dst, "already"
    sys.exit("move: the word is not where the owner's note says")


def fix_raw_after_move(cell, src, dst, word):
    """the poem's raw_text keeps the hemistichs one after the other with a gap between them; the moved word must sit on its new side of the gap"""
    import re
    raw = cell.value or ""
    if dst.split()[-1:] == [word] and len(dst.split()) > 1:               # the word now ends dst: it used to start the next hemistich
        last = dst.split()[-2]
        cell.value = re.sub(re.escape(last) + r"(\s+)" + re.escape(word), lambda m: last + " " + word + m.group(1), raw, count=1)
    elif dst.split()[:1] == [word] and len(dst.split()) > 1:              # the word now starts dst: it used to end the previous hemistich
        first = dst.split()[1]
        cell.value = re.sub(re.escape(word) + r"(\s+)" + re.escape(first), lambda m: m.group(1) + word + " " + first, raw, count=1)


def _check(status, hid):
    if status in ("missing", "ambiguous"):
        sys.exit(f"{hid}: the old word is {status} in the line; text_corrections.tsv does not match the data")


def apply_workbook(wb, normalise, fixes=None):
    """DS01 workbook object (openpyxl) -> the list of hemistich_ids changed."""
    fixes = load_fixes() if fixes is None else fixes
    ws_h, ws_p = wb["hemistichs"], wb["poems"]
    head = {c.value: c.column - 1 for c in ws_h[1]}
    phead = {c.value: c.column - 1 for c in ws_p[1]}
    rows = {r[head["hemistich_id"]].value: r for r in ws_h.iter_rows(min_row=2)}
    prow = {r[0].value: r for r in ws_p.iter_rows(min_row=2)}
    changed = []
    for hid, old, new, why in fixes:
        r = rows.get(hid)
        if r is None:
            continue                                            # that poem is not in this build
        if new.startswith(MOVE):
            dst = rows[new[len(MOVE):]]
            a, b, st = move_word(r[head["original_text"]].value, dst[head["original_text"]].value, old)
            fix_raw_after_move(prow[r[head["poem_id"]].value][phead["raw_text"]], a, b, old)
            if st == "applied":
                r[head["original_text"]].value, dst[head["original_text"]].value = a, b
                r[head["normalised_text"]].value, dst[head["normalised_text"]].value = normalise(a), normalise(b)
                changed.append(hid)
                if "manual_applied" in wb.sheetnames:
                    wb["manual_applied"].append([r[head["poem_id"]].value, "owner text correction", f"{hid}: one word moved to {new[len(MOVE):]}, {why}"])
            continue                                            # the poem's raw_text keeps the same word order
        before = r[head["original_text"]].value
        text, st = fix_text(before, old, new)
        _check(st, hid)
        if st == "already":
            continue
        r[head["original_text"]].value = text
        r[head["normalised_text"]].value = normalise(text)
        p = prow[r[head["poem_id"]].value][phead["raw_text"]]
        p.value, st2 = fix_raw(p.value, before, text, old, new)
        _check(st2, hid + " (raw_text)")
        changed.append(hid)
        if "manual_applied" in wb.sheetnames:
            wb["manual_applied"].append([r[head["poem_id"]].value, "owner text correction", f"{hid}: one word, {why}"])
    return changed


def lock_of(path):
    return os.path.join(os.path.dirname(path), "~$" + os.path.basename(path))


def apply_owner_workbook(path, fixes=None):
    """The pronunciation workbook: original_text of the lines in train / val / test. Refuses if Excel has the file open."""
    from openpyxl import load_workbook
    fixes = load_fixes() if fixes is None else fixes
    if os.path.exists(lock_of(path)):
        print(f"skipped {path}: open in Excel ({lock_of(path)}). Close it and run text_fixes.py again.")
        return None
    wb = load_workbook(path)
    todo = {}
    for f in fixes:
        todo.setdefault(f[0], []).append(f)
    changed = []
    for sheet in ("train", "val", "test"):
        if sheet not in wb.sheetnames:
            continue
        ws = wb[sheet]
        head = {c.value: c.column for c in ws[1] if c.value}
        for row in range(2, ws.max_row + 1):
            for f in todo.get(ws.cell(row, head["hemistich_id"]).value, []):
                cell = ws.cell(row, head["original_text"])
                if f[2].startswith(MOVE):
                    continue                                   # a word that belongs to the neighbouring hemistich: handled below
                text, st = fix_text(cell.value, f[1], f[2])
                _check(st, f[0])
                if st == "applied":
                    cell.value = text
                    changed.append(f[0])
        rowof = {ws.cell(r, head["hemistich_id"]).value: r for r in range(2, ws.max_row + 1)}
        for f in fixes:
            if f[2].startswith(MOVE) and f[0] in rowof and f[2][len(MOVE):] in rowof:
                a, b = ws.cell(rowof[f[0]], head["original_text"]), ws.cell(rowof[f[2][len(MOVE):]], head["original_text"])
                a.value, b.value, st = move_word(a.value, b.value, f[1])
                if st == "applied":
                    changed.append(f[0])
    if changed:
        os.makedirs("data/backup", exist_ok=True)
        base = os.path.splitext(os.path.basename(path))[0]
        shutil.copy2(path, f"data/backup/{base}_before_textfix_{datetime.datetime.now():%Y%m%d_%H%M%S}.xlsx")
        wb.save(path)
    print(f"workbook original_text corrected: {changed or 'nothing to do'}")
    return changed


def main():
    from openpyxl import load_workbook
    ap = argparse.ArgumentParser()
    ap.add_argument("--ds01", default="data/ds01/DS01_poems.xlsx")
    ap.add_argument("--workbook", default="data/ds03/owner/prosodic_emirati_pronunciation.xlsx")
    a = ap.parse_args()
    sys.path.insert(0, HERE)
    if os.path.exists(lock_of(a.ds01)):
        sys.exit(f"{a.ds01} is open in Excel: close it first")
    wb = load_workbook(a.ds01)
    sheet = wb["hemistichs"]
    done = apply_workbook(wb, lambda s: s.replace("ـ", ""))
    if done:
        os.makedirs("data/backup", exist_ok=True)
        shutil.copy2(a.ds01, f"data/backup/DS01_poems_before_textfix_{datetime.datetime.now():%Y%m%d_%H%M%S}.xlsx")
        wb.save(a.ds01)
    print(f"DS01 corrected: {done or 'nothing to do'}")
    apply_owner_workbook(a.workbook)


if __name__ == "__main__":
    main()
