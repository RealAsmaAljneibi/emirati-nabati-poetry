#!/usr/bin/env python3
"""
expert_marks_to_reading.py - copy Bu Nasser's marks (`reading_expert`) into the owner's working column `reading` (owner
instruction, 31 Oct 2026: "all Bu Nasser readings in the same reading column I am working on").

Only rows whose `reading` is EMPTY are filled; a typed reading is never touched. `reading_expert` stays as it is (the
record of what he wrote). Each filled row gets marks_source = bu-nasser-marks and reading_status = draft. His text is a
partial reading (he marks only where the harakah is in doubt), so while `reading` still equals `reading_expert` and the
marks_source is unchanged, `ds03_sync pull` keeps it as expert_marks: never scanned, never a vote for the poem's blueprint.
The moment the owner edits the line (or changes marks_source), it is her reading and is scanned like any other.

Usage: python pipeline/expert_marks_to_reading.py [--check]   (close Excel first; the workbook is backed up first)
"""
import argparse, os, sys
from openpyxl import load_workbook

sys.path.insert(0, os.path.dirname(__file__))
import ds03_sync as sync

XLSX = "data/ds03/owner/prosodic_emirati_pronunciation.xlsx"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workbook", default=XLSX)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    wb = load_workbook(a.workbook)
    todo = []
    for s in sync.SHEETS:
        ws = wb[s]
        col = {c.value: c.column for c in ws[1] if c.value}
        for r in range(2, ws.max_row + 1):
            exp = (ws.cell(r, col["reading_expert"]).value or "").strip()
            if exp and not (ws.cell(r, col["reading"]).value or "").strip():
                todo.append((ws, col, r, exp))
    print(f"{len(todo)} lines have Bu Nasser's marks and an empty reading")
    if a.check or not todo:
        return
    sync.lock_check(a.workbook)
    sync.backup(a.workbook, "_before_expert_to_reading")
    for ws, col, r, exp in todo:
        ws.cell(r, col["reading"]).value = exp
        ws.cell(r, col["marks_source"]).value = sync.EXPERT_COPY
        ws.cell(r, col["reading_status"]).value = "draft"
    wb.save(a.workbook)
    print("copied into `reading` (marks_source = bu-nasser-marks); existing readings untouched")


if __name__ == "__main__":
    main()
