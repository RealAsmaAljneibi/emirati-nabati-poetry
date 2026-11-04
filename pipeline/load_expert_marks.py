#!/usr/bin/env python3
"""
load_expert_marks.py - put a poem the expert (Bu Nasser) supplied WITH harakat into the pronunciation workbook, column
`reading_expert`, next to the lines of the same poem. The input is a Word file with one table per poem: a row per bayt, the ṣadr in the
first cell and the ʿajuz in the last (the middle cell is empty).

His convention (owner, 30 Oct 2026): he writes a harakah only where the pronunciation could be confused; where everybody
agrees he writes none. So his text is NOT a complete reading: it is stored as source `expert_marks`, never scanned and never
chosen as the reading. ds03_sync.py compares it with the owner's `reading` of the same line (column `expert_check`).

Each table is matched to a DS01 poem by the letters of its lines (marks stripped), and its rows are aligned to the poem's bayts
in order by letter similarity, so a bayt one of the two texts lacks does not shift the rest. A poem that is not yet in the workbook
is added to its split sheet (rows copied from DS01, nothing typed), so it is ready for the owner's tashkeel.
A line whose letters differ from DS01 (a spelling difference) is still stored; the difference is printed so the owner can
decide whether it is a correction for text_corrections.tsv. original_text and reading are never written.

Usage: python pipeline/load_expert_marks.py FILE.docx [--check] [--poem ZAY-0039 (single-table files)] [--force]   (close Excel first)
       --check only reports the matching and alignment; it writes nothing and needs no closed Excel.
"""
import argparse, collections, difflib, json, os, re, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "src"))
import ds03_sync as sync

XLSX = sync.XLSX


def skeleton(s):
    s = "".join(c for c in unicodedata.normalize("NFC", s or "") if not unicodedata.combining(c) and c != "ـ")
    s = re.sub(r"[أإآٱ]", "ا", s).replace("ى", "ي").replace("ة", "ه")
    return re.sub(r"[^\w]", "", s)


MIN_SIM = 0.6


def read_tables(path):
    """one list of (sadr, ajuz) per table of the Word file"""
    from docx import Document
    out = []
    for t in Document(path).tables:
        rows = [[c.text.strip() for c in r.cells] for r in t.rows]
        assert all(len(r) >= 2 for r in rows), "expected tables with a sadr cell and an ajuz cell per row"
        out.append([(r[0], r[-1]) for r in rows])
    return out


def read_table(path):
    return read_tables(path)[0]


def find_poem(rows, hems):
    """the poem most of the table's lines belong to"""
    owner = {}
    for h in hems:
        if h["original_text"]:
            owner.setdefault(skeleton(h["original_text"]), set()).add(h["poem_id"])
    votes = collections.Counter(p for line in rows for t in line for p in owner.get(skeleton(t), ()))
    if not votes or (len(votes) > 1 and votes.most_common(2)[0][1] == votes.most_common(2)[1][1]):
        sys.exit(f"cannot tell the poem ({dict(votes) or 'no line matches'}): pass --poem")
    return votes.most_common(1)[0][0]


def _sim(a, b):
    return difflib.SequenceMatcher(None, skeleton(a), skeleton(b)).ratio()


def align(rows, bayts):
    """rows: [(sadr, ajuz)] of the expert; bayts: {n: (sadr, ajuz)} of DS01. -> {row index: bayt n}, monotonic, best total
    similarity; a row or bayt without a partner (similarity < MIN_SIM) is skipped."""
    ns = sorted(bayts)
    R, N = len(rows), len(ns)
    gain = [[0.0] * N for _ in range(R)]
    for i, (s, a) in enumerate(rows):
        for j, n in enumerate(ns):
            sim = (_sim(s, bayts[n][0] or "") + _sim(a, bayts[n][1] or "")) / 2
            gain[i][j] = sim if sim >= MIN_SIM else 0.0
    best = [[0.0] * (N + 1) for _ in range(R + 1)]
    for i in range(R - 1, -1, -1):
        for j in range(N - 1, -1, -1):
            best[i][j] = max(best[i + 1][j], best[i][j + 1], gain[i][j] + best[i + 1][j + 1] if gain[i][j] else 0.0)
    out, i, j = {}, 0, 0
    while i < R and j < N:
        if gain[i][j] and best[i][j] == gain[i][j] + best[i + 1][j + 1]:
            out[i], i, j = ns[j], i + 1, j + 1
        elif best[i][j] == best[i + 1][j]:
            i += 1
        else:
            j += 1
    return out


def corpus_bayts(poem, hems):
    out = {}
    for h in hems:
        if h["poem_id"] == poem and h["position"] in ("sadr", "ajuz"):
            out.setdefault(h["bayt_no"], ["", ""])["sadr ajuz".split().index(h["position"])] = h["original_text"] or ""
    return out


def plan(path, hems, only_poem=None):
    """-> [{poem, rows, pairs: [(hemistich_id, expert_text, corpus_text|None)], skipped_rows, unmatched_bayts, differ}]"""
    tables = read_tables(path)
    if only_poem and len(tables) > 1:
        sys.exit("--poem is for a file with one table")
    out = []
    for k, rows in enumerate(tables, 1):
        poem = only_poem or find_poem(rows, hems)
        bayts = corpus_bayts(poem, hems)
        al = align(rows, bayts)
        pairs, differ = [], []
        for i, (s, a) in enumerate(rows):
            n = al.get(i)
            for pos, text in (("S", s), ("A", a)):
                hid = f"{poem}_{n}_{pos}" if n else None
                corpus = next((h["original_text"] for h in hems if h["hemistich_id"] == hid), None) if hid else None
                if hid:
                    pairs.append((hid, text, corpus))
                if hid and skeleton(text) != skeleton(corpus or ""):
                    differ.append((hid, text, corpus))
        out.append({"table": k, "poem": poem, "rows": len(rows), "pairs": pairs, "differ": differ,
                    "skipped_rows": [i + 1 for i in range(len(rows)) if i not in al],
                    "unmatched_bayts": [n for n in bayts if n not in al.values()]})
    dup = [p for p, c in collections.Counter(x["poem"] for x in out).items() if c > 1]
    if dup:
        sys.exit(f"two tables match the same poem {dup}: check the file")
    return out


def add_poem(wb, poem, poem_row, hems):
    """append a DS01 poem to its split sheet (rows as build_ds03_readings makes them; nothing typed) and to the poems sheet"""
    from copy import copy
    sheet = poem_row["split"]
    ws = wb[sheet]
    head = {c.value: c.column for c in ws[1] if c.value}
    last = ws.max_row
    lines = sorted((h for h in hems if h["poem_id"] == poem), key=lambda h: (h["bayt_no"], h["position"] != "sadr"))
    ar = {"sadr": "صدر", "ajuz": "عجز"}
    for h in lines:
        r = ws.max_row + 1
        for c in range(1, ws.max_column + 1):
            src, dst = ws.cell(last, c), ws.cell(r, c)
            dst.font, dst.fill, dst.alignment, dst.border = copy(src.font), copy(src.fill), copy(src.alignment), copy(src.border)
            dst.protection = copy(src.protection)
        for k, v in (("hemistich_id", h["hemistich_id"]), ("poem_id", poem), ("bayt_no", h["bayt_no"]),
                     ("position", ar.get(h["position"], h["position"])), ("original_text", h["original_text"])):
            ws.cell(r, head[k]).value = v
    from openpyxl.utils import get_column_letter as L
    ws.auto_filter.ref = f"A1:{L(ws.auto_filter.ref and ws.max_column)}{ws.max_row}"
    for dv in ws.data_validations.dataValidation:
        if any(rng.min_col == head["disputed"] for rng in dv.sqref.ranges):
            dv.sqref = type(dv.sqref)(f"{L(head['disputed'])}2:{L(head['disputed'])}{ws.max_row}")
    wp = wb["poems"]
    ph = {c.value: c.column for c in wp[1] if c.value}
    r = wp.max_row + 1
    for k, v in (("poem_id", poem), ("split", sheet), ("title", poem_row["title"]), ("poet", poem_row["poet"]),
                 ("source_ref", poem_row["source_ref"]), ("n_abyat", poem_row["n_abyat"]), ("hemistichs", len(lines))):
        wp.cell(r, ph[k]).value = v
    for c in range(1, wp.max_column + 1):
        src, dst = wp.cell(r - 1, c), wp.cell(r, c)
        dst.font, dst.fill, dst.alignment, dst.border = copy(src.font), copy(src.fill), copy(src.alignment), copy(src.border)
    return len(lines)


def fix_poem_formulas(wb):
    """typed / ok counters of the poems sheet by column NAME (they pointed at fixed letters that moved when
    reading_expert was inserted)"""
    from openpyxl.utils import get_column_letter as L
    wp = wb["poems"]
    ph = {c.value: c.column for c in wp[1] if c.value}
    for r in range(2, wp.max_row + 1):
        sheet = wp.cell(r, ph["split"]).value
        if sheet not in wb.sheetnames:
            continue
        sh = {c.value: c.column for c in wb[sheet][1] if c.value}
        wp.cell(r, ph["typed"]).value = f'=COUNTIFS({sheet}!B:B,A{r},{sheet}!{L(sh["reading"])}:{L(sh["reading"])},"<>")'
        wp.cell(r, ph["ok"]).value = f'=COUNTIFS({sheet}!B:B,A{r},{sheet}!{L(sh["check"])}:{L(sh["check"])},"ok")'


def report(plans, in_wb):
    for p in plans:
        tag = "in workbook" if p["poem"] in in_wb else "to add"
        print(f"table {p['table']:>2} -> {p['poem']}: {p['rows']} rows, {len(p['pairs'])} lines aligned ({tag})"
              + (f"; expert rows without a DS01 bayt: {p['skipped_rows']}" if p["skipped_rows"] else "")
              + (f"; DS01 bayts without an expert row: {p['unmatched_bayts']}" if p["unmatched_bayts"] else ""))
        for hid, text, corpus in p["differ"]:
            print(f"    spelling differs from DS01 (not changed): {hid}")


def main():
    from openpyxl import load_workbook
    ap = argparse.ArgumentParser()
    ap.add_argument("docx")
    ap.add_argument("--poem")
    ap.add_argument("--workbook", default=XLSX)
    ap.add_argument("--ds01", default="data/ds01/export")
    ap.add_argument("--check", action="store_true", help="report only; write nothing")
    ap.add_argument("--force", action="store_true", help="replace a different reading_expert already in the workbook")
    a = ap.parse_args()
    hems = sync.read_jsonl(os.path.join(a.ds01, "hemistichs.jsonl"))
    poems = {p["poem_id"]: p for p in sync.read_jsonl(os.path.join(a.ds01, "poems.jsonl"))}
    plans = plan(a.docx, hems, a.poem)
    where = {}
    wb = load_workbook(a.workbook, read_only=a.check)
    for sheet in sync.SHEETS:
        if sheet in wb.sheetnames:
            rows = wb[sheet].iter_rows(values_only=True)
            head = next(rows)
            i = head.index("hemistich_id")
            where.update({r[i]: sheet for r in rows if r[i]})
    in_wb = {h.rsplit("_", 2)[0] for h in where}
    report(plans, in_wb)
    if a.check:
        return
    sync.lock_check(a.workbook)
    sync.backup(a.workbook, "_before_expert_marks")
    added = {}
    for p in plans:
        if p["poem"] not in in_wb:
            added[p["poem"]] = add_poem(wb, p["poem"], poems[p["poem"]], hems)
    for sheet in sync.SHEETS:
        if sheet in wb.sheetnames:
            sync.place_expert_column(wb[sheet])           # all sheets get the column in the same place
    where = {}
    for sheet in sync.SHEETS:
        if sheet in wb.sheetnames:
            ws = wb[sheet]
            head = {c.value: c.column for c in ws[1] if c.value}
            for r in range(2, ws.max_row + 1):
                where[ws.cell(r, head["hemistich_id"]).value] = (sheet, r)
    written, kept = 0, []
    for p in plans:
        for hid, text, corpus in p["pairs"]:
            sheet, r = where[hid]
            ws = wb[sheet]
            col = {c.value: c.column for c in ws[1] if c.value}["reading_expert"]      # directly after `reading`
            cell = ws.cell(r, col)
            text = unicodedata.normalize("NFC", text.strip())
            if cell.value and cell.value != text and not a.force:
                kept.append(hid)
                continue
            cell.value = text
            written += 1
    fix_poem_formulas(wb)
    wb.save(a.workbook)
    print(f"{written} lines written to reading_expert; poems added to the workbook: {added or 'none'}; "
          f"original_text and reading untouched")
    if kept:
        print("kept the different text already there (use --force to replace):", kept)


if __name__ == "__main__":
    main()
