#!/usr/bin/env python3
"""
apply_mashtour.py - bring the existing data/ds01/DS01_poems.xlsx in line with the mashtour ruling
(30 Oct 2026, see mashtour.py) without a full `make extract`: the lines of ZAY-0062/0063/0091/0092 become one
bayt each (position "mashtour", id {poem}_{n}_M), n_abyat and the extraction_log follow. original_text is carried
over unchanged. Idempotent: poems already in the new shape are left alone. `make extract` gives the same result
(extract_poems.py uses the same module).

Usage: python pipeline/apply_mashtour.py [--ds01 data/ds01/DS01_poems.xlsx]   (close Excel first)
"""
import argparse, os, sys
from openpyxl import load_workbook

sys.path.insert(0, os.path.dirname(__file__))
import mashtour


def apply(path):
    if os.path.exists(os.path.join(os.path.dirname(path) or ".", "~$" + os.path.basename(path))):
        sys.exit(f"{path} is open in Excel (lock file found): close it first")
    wb = load_workbook(path)
    ws_h, ws_p, ws_r, ws_m = wb["hemistichs"], wb["poems"], wb["extraction_log"], wb["manual_applied"]
    rows = list(ws_h.iter_rows(values_only=True))
    head, body = rows[0], rows[1:]
    new_rows, changed = [], {}
    for pid in dict.fromkeys(r[1] for r in body):
        block = [r for r in body if r[1] == pid]
        if pid not in mashtour.MASHTOUR_POEMS or all(r[3] == mashtour.POSITION for r in block):
            new_rows += block
            continue
        lines = [(r[4], r[5]) for r in sorted(block, key=lambda r: (r[2], r[3] != "sadr")) if r[4]]
        new_rows += [[mashtour.new_id(pid, n), pid, n, mashtour.POSITION, t, norm] for n, (t, norm) in enumerate(lines, 1)]
        changed[pid] = len(lines)
    if not changed:
        print("nothing to do: DS01 already has the mashtour shape")
        return changed
    ws_h.delete_rows(2, ws_h.max_row)
    for r in new_rows:
        ws_h.append(list(r))
    col = {c.value: c.column for c in ws_p[1]}
    for row in ws_p.iter_rows(min_row=2):
        pid = row[0].value
        if pid in changed:
            row[col["n_abyat"] - 1].value = changed[pid]
    for row in ws_r.iter_rows(min_row=2):
        pid = row[0].value
        if pid in changed:
            row[2].value = changed[pid]
            notes = [x for x in str(row[3].value or "").split("; ")
                     if not x.startswith(("one-column layout paired", "odd number of lines", "missing ajuz"))]
            row[3].value = "; ".join(["mashtour: each printed line is a full bayt (owner ruling, 30 Oct 2026)"] + notes)
    for pid in changed:
        ws_m.append([pid, "owner ruling", "mashtour: one bayt per printed line (replaces the 27 Oct pairing)"])
    wb.save(path)
    print("mashtour applied:", changed)
    return changed


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ds01", default="data/ds01/DS01_poems.xlsx")
    apply(ap.parse_args().ds01)
