#!/usr/bin/env python3
"""
drop_empty_bayts.py - remove a bayt that has no letters (the extraction left only stray diacritics) from DS01 and from the pronunciation workbook,
and renumber the later bayts of that poem (owner, 1 Nov 2026: "this row is empty, I checked the book, there is no bayt here, delete it").
Ids after the bayt move down by one in both files, so a hemistich keeps its reading, notes and status. Ids elsewhere never change.
Usage: python pipeline/drop_empty_bayts.py MIT-0119 4        (close Excel first; both files are backed up)
"""
import datetime, os, re, shutil, sys
from openpyxl import load_workbook

DS01 = "data/ds01/DS01_poems.xlsx"
WORKBOOK = "data/ds03/owner/prosodic_emirati_pronunciation.xlsx"
LETTER = re.compile("[ء-ي]")
HID = re.compile(r"^(?P<p>[A-Z]+-\d+)_(?P<b>\d+)_(?P<h>[SAM])$")


def renumber(hid, poem, gone):
    m = HID.match(hid or "")
    if not m or m["p"] != poem:
        return hid
    b = int(m["b"])
    return f"{poem}_{b - 1}_{m['h']}" if b > gone else hid


def backup(path, tag):
    os.makedirs("data/backup", exist_ok=True)
    base = os.path.splitext(os.path.basename(path))[0]
    shutil.copy2(path, f"data/backup/{base}_before_{tag}_{datetime.datetime.now():%Y%m%d_%H%M%S}.xlsx")


def lock(path):
    return os.path.join(os.path.dirname(path), "~$" + os.path.basename(path))


def run(poem, gone):
    for p in (DS01, WORKBOOK):
        if os.path.exists(lock(p)):
            sys.exit(f"{p} is open in Excel: close it first")
    # ---- DS01
    wb = load_workbook(DS01)
    ws = wb["hemistichs"]
    head = {c.value: c.column for c in ws[1]}
    rows = [r for r in range(2, ws.max_row + 1) if ws.cell(r, head["poem_id"]).value == poem and ws.cell(r, head["bayt_no"]).value == gone]
    if not rows:
        sys.exit(f"{poem} bayt {gone}: nothing to drop (already done?)")
    for r in rows:
        if LETTER.search(ws.cell(r, head["original_text"]).value or ""):
            sys.exit(f"{ws.cell(r, head['hemistich_id']).value} has letters: not an empty bayt")
    junk = [ws.cell(r, head["original_text"]).value for r in rows]
    for r in sorted(rows, reverse=True):
        ws.delete_rows(r)
    for r in range(2, ws.max_row + 1):
        if ws.cell(r, head["poem_id"]).value == poem and ws.cell(r, head["bayt_no"]).value > gone:
            ws.cell(r, head["bayt_no"]).value -= 1
            ws.cell(r, head["hemistich_id"]).value = renumber(ws.cell(r, head["hemistich_id"]).value, poem, gone)
    for name in ("footnote_refs", "footnotes", "glossary"):          # none of them mentions this poem today; kept consistent anyway
        if name in wb.sheetnames:
            s2 = wb[name]
            h2 = {c.value: c.column for c in s2[1]}
            for r in range(2, s2.max_row + 1):
                if "hemistich_id" in h2:
                    s2.cell(r, h2["hemistich_id"]).value = renumber(s2.cell(r, h2["hemistich_id"]).value, poem, gone)
                if "bayt_no" in h2 and "poem_id" in h2 and s2.cell(r, h2["poem_id"]).value == poem and (s2.cell(r, h2["bayt_no"]).value or 0) > gone:
                    s2.cell(r, h2["bayt_no"]).value -= 1
    wp = wb["poems"]
    hp = {c.value: c.column for c in wp[1]}
    for r in range(2, wp.max_row + 1):
        if wp.cell(r, hp["poem_id"]).value == poem:
            wp.cell(r, hp["n_abyat"]).value -= 1
            lines = (wp.cell(r, hp["raw_text"]).value or "").split("\n")
            kept = [ln for ln in lines if LETTER.search(ln)]
            assert len(lines) - len(kept) == 1, "expected exactly one letterless line in raw_text"
            wp.cell(r, hp["raw_text"]).value = "\n".join(kept)
    wb["manual_applied"].append([poem, "owner text correction", f"bayt {gone} had no letters (stray diacritics only): deleted, later bayts renumbered"])
    backup(DS01, "dropbayt")
    wb.save(DS01)
    # ---- the owner's workbook
    wb = load_workbook(WORKBOOK)
    n = 0
    for sheet in ("train", "val", "test"):
        ws = wb[sheet]
        head = {c.value: c.column for c in ws[1] if c.value}
        gone_rows = [r for r in range(2, ws.max_row + 1)
                     if (HID.match(ws.cell(r, head["hemistich_id"]).value or "") or {"p": None})["p"] == poem
                     and int(HID.match(ws.cell(r, head["hemistich_id"]).value)["b"]) == gone]
        for r in sorted(gone_rows, reverse=True):
            ws.delete_rows(r); n += 1
        for r in range(2, ws.max_row + 1):
            cell = ws.cell(r, head["hemistich_id"])
            cell.value = renumber(cell.value, poem, gone)
    backup(WORKBOOK, "dropbayt")
    wb.save(WORKBOOK)
    print(f"{poem}: bayt {gone} deleted ({len(rows)} hemistichs in DS01, {n} rows in the workbook); later bayts renumbered. Run make ds01-export ds12-segmentation ds03-all.")


if __name__ == "__main__":
    run(sys.argv[1], int(sys.argv[2]))
