#!/usr/bin/env python3
"""
poet_disjoint_slice.py - the test poems whose poet has no poem in the DS01 train split (owner ruling, 31 Oct 2026).

The split stays poem-level (ADR-0002: test is poem-disjoint, not poet-disjoint). This slice is reported separately in every
evaluation. The NLP proposal says the test set is poet-disjoint; the deviation is recorded in ADR-0006.
Poets are compared by poet_key (data/ds01/DS01_poets.csv maps every spelling in the books to one key).

Writes data/ds03/tables/poet_disjoint_slice.csv (poem_id, poet, poet_key, in_workbook, gold_priority).
Usage: python pipeline/poet_disjoint_slice.py
"""
import csv, json, os, re

DS01 = "data/ds01/export/poems.jsonl"
POETS = "data/ds01/DS01_poets.csv"
OUT = "data/ds03/tables/poet_disjoint_slice.csv"


def keyer():
    spell = {}
    for r in csv.DictReader(open(POETS, encoding="utf-8")):
        for s in str(r["spellings_in_book"]).split(" | "):
            spell[s.strip()] = r["poet_key"]
    return lambda poet: spell.get((poet or "").strip(), (poet or "").strip())


def slice_poems(poems):
    key = keyer()
    train = {key(p["poet"]) for p in poems if p["split"] == "train"}
    return [(p["poem_id"], p["poet"], key(p["poet"])) for p in poems if p["split"] == "test" and key(p["poet"]) not in train]


if __name__ == "__main__":
    poems = [json.loads(l) for l in open(DS01, encoding="utf-8")]
    rows = slice_poems(poems)
    from openpyxl import load_workbook
    wb = load_workbook("data/ds03/owner/prosodic_emirati_pronunciation.xlsx", read_only=True)
    ws = list(wb["poems"].iter_rows(values_only=True))
    h = ws[0]
    gp = {r[0]: r[h.index("gold_priority")] for r in ws[1:]}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["poem_id", "poet", "poet_key", "in_workbook", "gold_priority"])
        for pid, poet, k in rows:
            w.writerow([pid, poet, k, "yes" if pid in gp else "no", gp.get(pid, "")])
    print(f"{len(rows)} test poems (of {sum(p['split'] == 'test' for p in poems)}) have a poet with no poem in train -> {OUT}")
    for pid, poet, k in rows:
        print(" ", pid, poet, "| in workbook:", gp.get(pid, "no"))
