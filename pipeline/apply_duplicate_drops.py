#!/usr/bin/env python3
"""
apply_duplicate_drops.py - remove poems the book prints twice from data/ds01/DS01_poems.xlsx (owner, 31 Oct 2026:
"delete duplicate poems even from my corpus"). The later printing is dropped, the first is kept (as extract_poems.py
does for Tannaf repeats). The list is data/manual/zz_DS01_review_duplicates.xlsx (sheet review, column A = the poem
to drop, column E = "... (same as <kept poem>)"), the same file `make extract` reads, so a re-extraction drops them too.

This edits the existing DS01 in place instead of re-extracting, because a re-extraction would lose the groups and the
owner's splits assigned since. Poem ids are not renumbered (the dropped ids stay as gaps). Removes the poem's rows from
`poems` and `hemistichs` (no footnote, glossary or link rows refer to them) and notes it in `manual_applied`.
Idempotent. Backs up first; refuses to run while Excel's lock file exists.

Usage: python pipeline/apply_duplicate_drops.py [--ds01 data/ds01/DS01_poems.xlsx] [--list data/manual/zz_DS01_review_duplicates.xlsx]
"""
import argparse, datetime, os, re, shutil, sys
from openpyxl import load_workbook


def read_list(path):
    rows = list(load_workbook(path, read_only=True)["review"].iter_rows(values_only=True))[1:]
    out = {}
    for r in rows:
        if r[0]:
            m = re.search(r"same as ([A-Z]{3}-\d{4})", str(r[4] or ""))
            out[r[0]] = m.group(1) if m else None
    return out


def apply(ds01, lst):
    drops = read_list(lst)
    lock = os.path.join(os.path.dirname(ds01) or ".", "~$" + os.path.basename(ds01))
    if os.path.exists(lock):
        sys.exit(f"{ds01} is open in Excel (lock file found): close it first")
    wb = load_workbook(ds01)
    ws_p, ws_h, ws_m = wb["poems"], wb["hemistichs"], wb["manual_applied"]
    have = {r[0].value for r in ws_p.iter_rows(min_row=2) if r[0].value}
    todo = {d: k for d, k in drops.items() if d in have}
    for d, k in todo.items():
        assert k is None or (k in have and k not in drops), f"{d}: the poem it duplicates ({k}) must stay in the corpus"
    if not todo:
        print("nothing to do: the duplicate poems are already gone")
        return todo
    os.makedirs("data/backup", exist_ok=True)
    shutil.copy2(ds01, f"data/backup/DS01_poems_before_duplicate_drops_{datetime.datetime.now():%Y%m%d_%H%M%S}.xlsx")
    for ws, col in ((ws_p, 0), (ws_h, 1)):
        for r in range(ws.max_row, 1, -1):
            if ws.cell(r, col + 1).value in todo:
                ws.delete_rows(r)
    for d, k in todo.items():
        ws_m.append([d, "dropped", f"owner (31 Oct 2026): printed twice in the book, same poem as {k}; first printing kept" if k
                     else "owner (31 Oct 2026): the poet is not Emirati (the project covers Emirati poets); see the review list"])
    wb.save(ds01)
    print("dropped duplicate poems:", todo)
    return todo


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ds01", default="data/ds01/DS01_poems.xlsx")
    ap.add_argument("--list", default="data/manual/zz_DS01_review_duplicates.xlsx")
    a = ap.parse_args()
    apply(a.ds01, a.list)
