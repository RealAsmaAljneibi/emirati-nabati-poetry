#!/usr/bin/env python3
"""
export_ds01.py - DS01 master corpus -> data/ds01/{poems,hemistichs,id_map}.jsonl (names and columns as in
Emirati_Poetry_Datasets_Spec3.xlsx, sheet "DS01 Poem corpus": "export to poems.jsonl + hemistichs.jsonl").

poems.jsonl      the columns of the DS01 poems sheet, plus verse_structure (shatrayn | mashtour), an addition to the spec
hemistichs.jsonl the spec columns; position is sadr | ajuz, or mashtour for a poem whose every line is a full bayt
                 (owner ruling 30 Oct 2026, mashtour.py; the spec's enum needs this third value)
id_map.jsonl     old_id -> new_id for every hemistich id that changed (the mashtour re-split)

original_text is copied exactly as in DS01 (an empty partner stays an empty string). Derived: rebuilt any time.

Usage: python pipeline/export_ds01.py [--ds01 data/ds01/DS01_poems.xlsx] [--out data/ds01/export]
"""
import argparse, collections, json, os, sys
from openpyxl import load_workbook

sys.path.insert(0, os.path.dirname(__file__))
import mashtour


def write_jsonl(path, rows):
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def read_ds01(ds01):
    wb = load_workbook(ds01, read_only=True)
    P = list(wb["poems"].iter_rows(values_only=True))
    H = list(wb["hemistichs"].iter_rows(values_only=True))
    return [dict(zip(P[0], r)) for r in P[1:]], [dict(zip(H[0], r)) for r in H[1:]]


def export(ds01, out):
    poems, hems = read_ds01(ds01)
    count = collections.Counter(h["poem_id"] for h in hems if h["original_text"])
    poems_out = [{**p, "verse_structure": "mashtour" if p["poem_id"] in mashtour.MASHTOUR_POEMS else "shatrayn"}
                 for p in poems]
    hems_out = [{**h, "original_text": h["original_text"] or ""} for h in hems]
    ids = [{"old_id": o, "new_id": n, "reason": why}
           for pid in sorted(mashtour.MASHTOUR_POEMS) for o, n, why in mashtour.id_map(pid, count[pid])]
    os.makedirs(out, exist_ok=True)
    write_jsonl(os.path.join(out, "poems.jsonl"), poems_out)
    write_jsonl(os.path.join(out, "hemistichs.jsonl"), hems_out)
    write_jsonl(os.path.join(out, "id_map.jsonl"), ids)
    return poems_out, hems_out, ids


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ds01", default="data/ds01/DS01_poems.xlsx")
    ap.add_argument("--out", default="data/ds01/export")
    a = ap.parse_args()
    poems, hems, ids = export(a.ds01, a.out)
    split = {p["poem_id"]: p["split"] for p in poems}
    n = collections.Counter(split[h["poem_id"]] for h in hems)
    print(f"DS01: {len(poems)} poems {dict(collections.Counter(split.values()))}; {len(hems)} hemistichs {dict(n)}; "
          f"{len(ids)} id_map rows -> {a.out}")
