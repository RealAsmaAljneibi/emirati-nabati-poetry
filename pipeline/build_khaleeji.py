#!/usr/bin/env python3
"""
build_khaleeji.py - the originality database: the owner's Khaleeji recited poems from the Gulf outside the UAE
(Nabat-AI DL project, public recordings, PUB-001), in the same structure as DS01, so a new poem can be checked
against them ("published before, by the same poet or by another?").

The Emirati recited poems are NOT here: they are in DS01 (extract_poems.py --khaleeji).
Audio and the DL labels are not used. SADA files (conversational speech) are not read.

Output (git-ignored): data/khaleeji/Khaleeji_originality_db.xlsx
  poems          : DS01 poem columns + country, poem_date; raw_text = all clips of the source_poem joined in order
  hemistichs     : DS01 hemistich columns (abyat grouped automatically from recitation clips, see khaleeji.py)
  extraction_log : grouping notes and status per poem (informational)
  matches_ds01   : abyat that closely match a DS01 hemistich or bayt (same verse in two sources)
Usage: python build_khaleeji.py --src "<DL project>/data/processed"
"""
import argparse, os

from openpyxl import Workbook, load_workbook

import khaleeji
from extract_poems import assign_split, norm_key, normalise_hemistich


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="the DL project's data/processed folder")
    ap.add_argument("--ds01", default="data/ds01/DS01_poems.xlsx")
    ap.add_argument("--out", default="data/khaleeji/Khaleeji_originality_db.xlsx")
    a = ap.parse_args()

    wb = Workbook()
    ws_p = wb.active; ws_p.title = "poems"
    ws_p.append(["poem_id", "group_id", "title", "poet", "era", "region", "source_type", "source_ref",
                 "permission", "raw_text", "n_abyat", "split", "phase1_use", "book_id", "page_start", "page_end", "link_type",
                 "country", "poem_date"])
    ws_h = wb.create_sheet("hemistichs")
    ws_h.append(["hemistich_id", "poem_id", "bayt_no", "position", "original_text", "normalised_text"])
    ws_r = wb.create_sheet("extraction_log")
    ws_r.append(["poem_id", "title", "n_abyat", "note", "status"])
    ws_m = wb.create_sheet("matches_ds01")
    ws_m.append(["hemistich_or_bayt", "poet", "text", "ds01_id", "ds01_poet", "ds01_text", "score", "same_poet"])

    ds01_bayts, ds01_poet = {}, {}
    if os.path.exists(a.ds01):
        d = load_workbook(a.ds01, read_only=True)
        ds01_poet = {r[0]: r[3] for r in list(d["poems"].iter_rows(values_only=True))[1:]}
        tmp = {}
        for r in list(d["hemistichs"].iter_rows(values_only=True))[1:]:
            tmp.setdefault(r[1], {}).setdefault(r[2], {})[r[3]] = r[5] or ""
        ds01_bayts = {p: [(v.get("sadr", ""), v.get("ajuz", "")) for _, v in sorted(bs.items())]
                      for p, bs in tmp.items()}
    book = khaleeji.BookIndex(ds01_bayts)

    seen, n = {}, 0
    for q in khaleeji.load(a.src):
        if q["country"] == "UAE":
            continue                                     # Emirati poems live in DS01
        n += 1
        pid, bayts = q["pid"], q["bayts"]
        raw = q["full_text"]          # every clip of this source_poem, in order, exactly as transcribed
        key = norm_key(" ".join(s + j for s, j in bayts))[:120]
        gid = seen.setdefault(key, pid) if key else pid
        ws_p.append([pid, gid, q["title"], q["poet"], "modern", q["country"] or "unknown (Gulf)", "recording",
                     f"{khaleeji.SRC_ID} Khaleeji recited poems, {q['source_poem']}", "public", raw, len(bayts),
                     assign_split(gid), False, khaleeji.SRC_ID, None, None, None, q["country"] or "unknown", q["date"]])
        for b, (s, j) in enumerate(bayts, 1):
            ws_h.append([f"{pid}_{b}_S", pid, b, "sadr", s, normalise_hemistich(s)])
            ws_h.append([f"{pid}_{b}_A", pid, b, "ajuz", j, normalise_hemistich(j)])
            for t, uid in ((s, f"{pid}_{b}_S"), (j, f"{pid}_{b}_A")):
                hit = book.best(t)
                if hit:
                    sc, did, dpid, dt = hit
                    ws_m.append([uid, q["poet"], t, did, ds01_poet.get(dpid), dt, sc,
                                 khaleeji.same_poet(q["poet"], ds01_poet.get(dpid))])
        ws_r.append([pid, q["title"], len(bayts), "; ".join(q["notes"]), f"automatic ({q['status']})"])
    for ws in wb.worksheets:
        ws.sheet_view.rightToLeft = True
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    wb.save(a.out)
    print(f"{n} Gulf poems (outside the UAE), {ws_h.max_row - 1} hemistichs, "
          f"{ws_m.max_row - 1} hemistichs matching DS01 -> {a.out}")


if __name__ == "__main__":
    main()
