"""data/ds01 export (export_ds01.py): the spec's poems.jsonl + hemistichs.jsonl, nothing lost or altered."""
import collections, json, os

import pytest
from openpyxl import load_workbook

DS01 = "data/ds01/DS01_poems.xlsx"
OUT = "data/ds01/export"
needs = pytest.mark.skipif(not (os.path.exists(DS01) and os.path.exists(f"{OUT}/hemistichs.jsonl")),
                           reason="run pipeline/export_ds01.py first")


def rows(name):
    return [json.loads(l) for l in open(f"{OUT}/{name}.jsonl", encoding="utf-8")]


@needs
def test_original_text_is_ds01_exactly():
    wb = load_workbook(DS01, read_only=True)
    ds01 = {r[0]: r[4] or "" for r in wb["hemistichs"].iter_rows(values_only=True, min_row=2)}
    assert {h["hemistich_id"]: h["original_text"] for h in rows("hemistichs")} == ds01


@needs
def test_split_is_the_owners_poem_level_split():
    wb = load_workbook(DS01, read_only=True)
    ds01 = {r[0]: r[11] for r in wb["poems"].iter_rows(values_only=True, min_row=2)}
    assert {p["poem_id"]: p["split"] for p in rows("poems")} == ds01
    assert collections.Counter(ds01.values()) == {"train": 334, "val": 63, "test": 103}


@needs
def test_mashtour_poems_are_single_lines():
    by = collections.defaultdict(list)
    for h in rows("hemistichs"):
        by[h["poem_id"]].append(h)
    poems = {p["poem_id"]: p for p in rows("poems")}
    for pid, want in (("ZAY-0062", 7), ("ZAY-0063", 13), ("ZAY-0091", 3), ("ZAY-0092", 3)):
        assert poems[pid]["verse_structure"] == "mashtour"
        assert [h["position"] for h in by[pid]] == ["mashtour"] * want
        assert [h["bayt_no"] for h in by[pid]] == list(range(1, want + 1))
    assert sum(p["verse_structure"] == "mashtour" for p in poems.values()) == 4


@needs
def test_id_map_covers_every_changed_id():
    ids = {h["hemistich_id"] for h in rows("hemistichs")}
    m = rows("id_map")
    assert len(m) == 30                                         # 26 remapped lines + 4 empty partners dropped
    assert {r["new_id"] for r in m if r["new_id"]} <= ids
    assert sum(r["new_id"] is None for r in m) == 4
