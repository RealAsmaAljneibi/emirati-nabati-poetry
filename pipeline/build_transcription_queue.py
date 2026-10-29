#!/usr/bin/env python3
"""
build_transcription_queue.py - list the OCR poems that still have no owner transcription, worst first,
and export the book pages for each as PNG so the owner can read them (e.g. in Gemini) and paste the poem
back into column E.

Writes (all under data/, git-ignored; book pages are never committed):
  data/manual/to_transcribe.xlsx      sheet "review": poem_id, title, n_abyat, issue, [empty: full poem]
                                      (if it exists it is never touched: the new queue is to_transcribe_2.xlsx ...)
  data/manual/pages/<poem_id>_p<N>.png

The owner's paste is picked up by `make extract` (manual_review.load reads data/manual/*.xlsx).
Usage: python build_transcription_queue.py [--dpi 130] [--no-images]
"""
import argparse, os, re, subprocess
from openpyxl import Workbook, load_workbook

import manual_review

BOOKS = {"TAN": "docs/diwans/BK-006/BK006_bin-tannaf-poetry.pdf",
         "MAJ": "docs/diwans/BK-005/BK005_poems-of-al-majidi.pdf"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ds01", default="data/processed/DS01_poems.xlsx")
    ap.add_argument("--dpi", type=int, default=130)
    ap.add_argument("--no-images", action="store_true")
    a = ap.parse_args()
    wb = load_workbook(a.ds01, read_only=True)
    done = set(manual_review.load())
    poems = [r for r in wb["poems"].iter_rows(values_only=True)][1:]
    hs = {}
    for r in wb["hemistichs"].iter_rows(values_only=True):
        if r[0] == "hemistich_id":
            continue
        hs.setdefault(r[1], []).append(r)
    review = {r[0]: r[3] for r in wb["extraction_log"].iter_rows(values_only=True) if r[0] != "poem_id"}
    rows = []
    for k, r in enumerate(poems):
        pid = r[0]
        if pid[:3] not in BOOKS or pid in done:
            continue
        pg = int(re.search(r"pdf p\.(\d+)", r[7]).group(1))
        nxt = next((int(re.search(r"pdf p\.(\d+)", q[7]).group(1)) for q in poems[k + 1:] if q[0][:3] == pid[:3]), pg)
        last = min(max(pg, nxt), pg + 2)
        h = hs.get(pid, [])
        empty = sum(1 for x in h if x[3] == "ajuz" and not x[4])
        issue = review.get(pid, "")
        joined = int(m.group(1)) if (m := re.search(r"\((\d+) tokens", issue)) else 0
        rows.append((empty + joined, pid, r[2], r[10], issue, pg, last))
    rows.sort(key=lambda x: (-x[0], x[1]))
    out = Workbook(); ws = out.active; ws.title = "review"
    ws.append(["poem_id", "title", "n_abyat", "issue", "full poem, if available", "pdf pages", "priority"])
    # The owner's filled files are NEVER opened for writing: a new queue always goes to a new file name.
    dest_xlsx, n = "data/manual/to_transcribe.xlsx", 2
    while os.path.exists(dest_xlsx):
        dest_xlsx, n = f"data/manual/to_transcribe_{n}.xlsx", n + 1
    os.makedirs("data/manual/pages", exist_ok=True)
    for pr, pid, title, n, issue, pg, last in rows:
        ws.append([pid, title, n, issue, None, f"{pg}-{last}" if last > pg else str(pg), pr])
        if not a.no_images:
            for p in range(pg, last + 1):
                dest = f"data/manual/pages/{pid}_p{p}"
                subprocess.run(["pdftoppm", "-r", str(a.dpi), "-f", str(p), "-l", str(p), "-png", "-singlefile",
                                BOOKS[pid[:3]], dest], check=True)
    ws.sheet_view.rightToLeft = True
    if not rows:
        print("nothing left to transcribe: no file written"); return
    out.save(dest_xlsx)
    print(f"{len(rows)} poems to transcribe -> {dest_xlsx}")


if __name__ == "__main__":
    main()
