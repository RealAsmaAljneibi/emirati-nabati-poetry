#!/usr/bin/env python3
"""
apply_owner_edits.py - copy readings Asma typed in a review workbook into the gold workbook.

She edits a review surface (the re-scan review workbook, sheet للمراجعة, column القراءة; or a balance workbook, sheet التصحيحات,
column القراءة بعد). This script moves those cells into `reading` of the gold workbook, one tag in `marks_source` per run, so that
rule zero holds: the text is hers, the script only carries it. Rows whose cell equals the current gold reading (after Unicode
normalisation) are skipped; empty cells are skipped. The gold workbook is backed up first and refused while its lock file exists.
Nothing else is touched; the tables are rebuilt afterwards with `ds03_sync.py all`.

  .venv/bin/python pipeline/apply_owner_edits.py --xlsx <review.xlsx> --sheet <name> --column <header> --tag owner-review-<date>
  add --dry-run to list the ids only.
"""
import argparse, datetime, os, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(os.path.dirname(HERE))
from openpyxl import load_workbook
import ds03_sync as sync

N = lambda s: unicodedata.normalize("NFC", str(s).strip()) if s is not None else ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--xlsx", required=True); ap.add_argument("--sheet", required=True); ap.add_argument("--column", required=True)
    ap.add_argument("--id-column", default="hemistich_id"); ap.add_argument("--tag", required=True)
    ap.add_argument("--gold", default=sync.XLSX); ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    ws = load_workbook(a.xlsx, read_only=True)[a.sheet]
    rows = ws.iter_rows(values_only=True); head = {k: i for i, k in enumerate(next(rows)) if k}
    edits = {}
    for r in rows:
        hid, txt = r[head[a.id_column]], N(r[head[a.column]])
        if hid and txt:
            edits[hid] = txt
    sync.lock_check(a.gold)
    wb = load_workbook(a.gold)
    todo, same = [], 0
    for sheet in sync.SHEETS:
        w = wb[sheet]; h = {c.value: c.column for c in w[1] if c.value}
        for row in range(2, w.max_row + 1):
            hid = w.cell(row, h["hemistich_id"]).value
            if hid in edits:
                if N(w.cell(row, h["reading"]).value) == edits[hid]:
                    same += 1
                else:
                    todo.append((sheet, row, hid, w, h))
    print(f"cells read: {len(edits)} | equal to gold (skipped): {same} | to write: {len(todo)}")
    for sheet, row, hid, *_ in todo:
        print(f"  {sheet} {hid}")
    if a.dry_run or not todo:
        return
    print("backup:", sync.backup(a.gold, "before_" + a.tag))
    for sheet, row, hid, w, h in todo:
        w.cell(row, h["reading"]).value = edits[hid]
        w.cell(row, h["marks_source"]).value = a.tag
    wb.save(a.gold)
    print(f"written: {len(todo)} readings, marks_source = {a.tag} -> {a.gold}")


if __name__ == "__main__":
    main()
