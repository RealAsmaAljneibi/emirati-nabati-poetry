#!/usr/bin/env python3
"""
add_book_poems_to_khaleeji.py - poems of the books whose poet is not Emirati go to the Khaleeji originality database
instead of DS01 (owner, 31 Oct 2026: "put those non-emirati in our khaleeji set - don't remove any poems").

The rows are copied unchanged (poem and hemistichs, ids kept: ZAY-0217, ZAY-0221, TAN-0113) from a DS01 workbook that
still has them (the backup made before they were dropped), with `country` and `poem_date` added. phase1_use is false.
Idempotent. Run it after `make khaleeji` (which rebuilds the database from the recordings and would lose them).
Backs up the database first; refuses to run while Excel's lock file exists.

Usage: python pipeline/add_book_poems_to_khaleeji.py [--from-ds01 data/backup/DS01_poems_before_duplicate_drops_20261031_143130.xlsx]
"""
import argparse, datetime, os, shutil, sys
from openpyxl import load_workbook

POEMS = {"ZAY-0217": "Kuwait", "ZAY-0221": "Bahrain", "TAN-0113": "Saudi Arabia"}      # country from the poet (owner: Dosari is Saudi)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from-ds01", default="data/backup/DS01_poems_before_duplicate_drops_20261031_143130.xlsx")
    ap.add_argument("--db", default="data/khaleeji/Khaleeji_originality_db.xlsx")
    a = ap.parse_args()
    if os.path.exists(os.path.join(os.path.dirname(a.db), "~$" + os.path.basename(a.db))):
        sys.exit(f"{a.db} is open in Excel (lock file found): close it first")
    src = load_workbook(a.from_ds01, read_only=True)
    wb = load_workbook(a.db)
    ws_p, ws_h = wb["poems"], wb["hemistichs"]
    have = {r[0].value for r in ws_p.iter_rows(min_row=2)}
    todo = [p for p in POEMS if p not in have]
    if not todo:
        print("nothing to do: the book poems are already in the Khaleeji database"); return
    shutil.copy2(a.db, f"data/backup/Khaleeji_originality_db_before_book_poems_{datetime.datetime.now():%Y%m%d_%H%M%S}.xlsx")
    head = [c.value for c in ws_p[1]]
    n_h = 0
    for r in list(src["poems"].iter_rows(values_only=True))[1:]:
        if r[0] in todo:
            row = list(r)[:17]
            row[12] = False                                  # phase1_use
            row[5] = POEMS[r[0]] if POEMS[r[0]] != "unknown (Gulf)" else "unknown (Gulf)"
            ws_p.append(row + [POEMS[r[0]], None])
    for r in list(src["hemistichs"].iter_rows(values_only=True))[1:]:
        if r[1] in todo:
            ws_h.append(list(r)[:6]); n_h += 1
    wb.save(a.db)
    print(f"added {len(todo)} poems and {n_h} hemistichs to {a.db}:", todo)


if __name__ == "__main__":
    main()
