#!/usr/bin/env python3
"""
import_typed_lines.py - copy readings the owner typed in a side file (one reading per row, column A, in the order of the
poem's hemistichs: sadr then ajuz of each bayt) into the `reading` column of the pronunciation workbook.

Hand transcription has priority (owner, 31 Oct 2026): a typed line replaces a pre-filled LLM draft (marks_source `hand`,
prefilled `no`, status draft) and a line is refused unless it resembles the printed text of its row (ratio >= 0.8, a
guard against a shifted row). A cell typed by hand in the workbook is never replaced. Backs up first, refuses to run while
Excel's lock file exists, and checks afterwards that no other `reading` cell changed.

Usage: python pipeline/import_typed_lines.py FILE.xlsx MIT-0055 [MIT-0063 ...]
       (poems are filled in the order given, taking the file's rows in sequence; a last poem may be partial)
"""
import difflib, os, re, shutil, sys, datetime
from openpyxl import load_workbook

XLSX = "data/ds03/owner/prosodic_emirati_pronunciation.xlsx"
strip = lambda s: re.sub(r"[ً-ْـ\sٰ]", "", s or "")


def main(path, poems):
    if os.path.exists(os.path.join(os.path.dirname(XLSX), "~$" + os.path.basename(XLSX))):
        sys.exit("the workbook is open in Excel (lock file found): close it first")
    typed = [r[0] for r in load_workbook(path, read_only=True).active.iter_rows(values_only=True) if r[0]]
    shutil.copy2(XLSX, f"data/backup/prosodic_emirati_pronunciation_before_typed_import_{datetime.datetime.now():%Y%m%d_%H%M%S}.xlsx")
    wb = load_workbook(XLSX)
    before = {}
    plan = []
    k = 0
    for pid in poems:
        for ws in (wb["train"], wb["val"], wb["test"]):
            head = {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}
            rows = [r for r in range(2, ws.max_row + 1) if ws.cell(r, head["poem_id"]).value == pid]
            if not rows:
                continue
            for r in rows:
                if k >= len(typed):
                    break
                orig = ws.cell(r, head["original_text"]).value
                ratio = difflib.SequenceMatcher(None, strip(typed[k]), strip(orig)).ratio()
                assert ratio >= 0.8, f"{ws.cell(r, head['hemistich_id']).value}: line {k + 1} does not match the printed text ({ratio:.2f})"
                plan.append((ws, head, r, typed[k])); k += 1
            break
        else:
            sys.exit(f"{pid} is not in the workbook")
    assert k == len(typed), f"{len(typed) - k} typed lines are left over"
    for ws in wb.worksheets[2:]:
        pass
    for name in ("train", "val", "test"):
        ws = wb[name]; head = {c.value: i + 1 for i, c in enumerate(ws[1]) if c.value}
        for r in range(2, ws.max_row + 1):
            before[ws.cell(r, head["hemistich_id"]).value] = ws.cell(r, head["reading"]).value
    done = 0
    for ws, head, r, text in plan:
        status = ws.cell(r, head["marks_source"]).value or ""
        cur = ws.cell(r, head["reading"]).value
        assert not cur or str(status).startswith("llm-fewshot"), f"row {r}: a hand-typed cell is there, not replaced"
        ws.cell(r, head["reading"]).value = text
        ws.cell(r, head["marks_source"]).value = "hand"
        ws.cell(r, head["prefilled"]).value = "no"
        ws.cell(r, head["reading_status"]).value = "draft"
        done += 1
    wb.save(XLSX)
    changed = set(h for ws, head, r, _ in plan for h in [ws.cell(r, head["hemistich_id"]).value])
    after = load_workbook(XLSX, read_only=True)
    n_other = 0
    for name in ("train", "val", "test"):
        L = list(after[name].iter_rows(values_only=True)); h = L[0]
        for a in L[1:]:
            hid = a[h.index("hemistich_id")]
            if hid not in changed and before.get(hid) != a[h.index("reading")]:
                n_other += 1
    print(f"imported {done} typed lines into {', '.join(poems)}; other reading cells changed: {n_other}")
    assert n_other == 0


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
