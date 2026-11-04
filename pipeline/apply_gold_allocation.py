#!/usr/bin/env python3
"""
apply_gold_allocation.py - DS03 gold allocation for the November model (docs/decisions/0006-ds03-gold-allocation.md).

Reads src/emirati_poetry/config/ds03_gold_allocation.tsv and, in the pronunciation workbook:
  1. appends the listed poems that are not in the workbook yet to their DS01 split sheet (empty `reading`), as
     load_expert_marks.add_poem does;
  2. fills two columns at the end of the `poems` sheet: gold_priority (gold = counts toward the split's gold target,
     reserve = stays in the split, lower priority) and typing_order (1 val, 2 train, 3 test).
No poem changes split, none is removed; original_text and reading are never written. Backs up first and refuses to run
while Excel's lock file exists (close Excel first).

Usage: python pipeline/apply_gold_allocation.py [--check]
"""
import argparse, csv, os, sys
from copy import copy

sys.path.insert(0, os.path.dirname(__file__))
import ds03_sync as sync
import load_expert_marks as lem

XLSX = "data/ds03/owner/prosodic_emirati_pronunciation.xlsx"
ALLOCATION = "src/emirati_poetry/config/ds03_gold_allocation.tsv"
ORDER = {"val": 1, "train": 2, "test": 3}


def read_allocation(path=ALLOCATION):
    rows = [r for r in csv.DictReader((l for l in open(path, encoding="utf-8") if not l.startswith("#")), delimiter="\t")]
    seen = [r["poem_id"] for r in rows]
    assert len(seen) == len(set(seen)), "a poem is listed twice"
    for r in rows:
        assert r["gold_priority"] == "gold" and int(r["typing_order"]) == ORDER[r["split"]], r
    return rows


def main():
    from openpyxl import load_workbook
    ap = argparse.ArgumentParser()
    ap.add_argument("--workbook", default=XLSX)
    ap.add_argument("--ds01", default="data/ds01/export")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    alloc = read_allocation()
    hems = sync.read_jsonl(os.path.join(a.ds01, "hemistichs.jsonl"))
    poems = {p["poem_id"]: p for p in sync.read_jsonl(os.path.join(a.ds01, "poems.jsonl"))}
    wrong = [r["poem_id"] for r in alloc if poems[r["poem_id"]]["split"] != r["split"]]
    assert not wrong, f"allocation names a split that is not the DS01 split: {wrong}"
    wb = load_workbook(a.workbook)
    have = {r[0].value for r in wb["poems"].iter_rows(min_row=2) if r[0].value}
    new = [r["poem_id"] for r in alloc if r["poem_id"] not in have]
    print(f"{len(alloc)} gold poems listed; {len(new)} to add to the workbook: {new}")
    if a.check:
        return
    sync.lock_check(a.workbook)
    sync.backup(a.workbook, "_before_gold_allocation")
    for pid in new:
        print(f"  {pid}: {lem.add_poem(wb, pid, poems[pid], hems)} lines")
    for s in sync.SHEETS:
        sync.place_expert_column(wb[s])
    ws = wb["poems"]
    head = {c.value: c.column for c in ws[1] if c.value}
    for name in ("gold_priority", "typing_order"):
        if name not in head:
            col = ws.max_column + 1
            src = ws.cell(1, col - 1)
            cell = ws.cell(1, col, name)
            cell.font, cell.fill, cell.alignment, cell.border = copy(src.font), copy(src.fill), copy(src.alignment), copy(src.border)
            ws.column_dimensions[cell.column_letter].width = 16
            head[name] = col
    gold = {r["poem_id"] for r in alloc}
    for r in range(2, ws.max_row + 1):
        pid = ws.cell(r, head["poem_id"]).value
        if not pid:
            continue
        ws.cell(r, head["gold_priority"]).value = "gold" if pid in gold else "reserve"
        ws.cell(r, head["typing_order"]).value = ORDER[ws.cell(r, head["split"]).value]
    lem.fix_poem_formulas(wb)
    wb.save(a.workbook)
    print("poems sheet: gold_priority and typing_order written; original_text and reading untouched")


if __name__ == "__main__":
    main()
