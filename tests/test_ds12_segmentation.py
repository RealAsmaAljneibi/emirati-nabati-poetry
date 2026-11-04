"""data/ds12/segmentation.jsonl (build_ds12_segmentation.py): spec columns, boundaries cut the DS01 lines."""
import json, os

import pytest

SEG = "data/ds12/segmentation.jsonl"
HEM = "data/ds01/export/hemistichs.jsonl"
needs = pytest.mark.skipif(not (os.path.exists(SEG) and os.path.exists(HEM)),
                           reason="run export_ds01.py and build_ds12_segmentation.py first")


def load(path):
    return [json.loads(l) for l in open(path, encoding="utf-8")]


@needs
def test_spec_columns_and_values():
    docs = load(SEG)
    assert len(docs) == 500
    for d in docs:
        assert list(d) == ["doc_id", "source_type", "raw_text", "boundaries"]
        assert d["source_type"] in {"book", "transcript"}
        assert all(b["type"] in {"hemistich", "bayt"} and 0 < b["offset"] <= len(d["raw_text"]) for b in d["boundaries"])


@needs
def test_boundaries_cut_the_ds01_lines():
    hems = {}
    for h in load(HEM):
        hems.setdefault(h["poem_id"], []).append(h)
    for d in load(SEG):
        starts, ends = 0, [b["offset"] for b in d["boundaries"] if b["type"] == "hemistich"]
        lines = [h for h in hems[d["doc_id"]] if h["position"] != "mashtour"]
        assert len(ends) == len(lines)
        prev = 0
        for h, end in zip(lines, ends):
            assert d["raw_text"].rfind(h["original_text"], prev, end) >= 0 or not h["original_text"]
            prev = end


@needs
def test_mashtour_lines_are_bayts_without_hemistich_boundaries():
    docs = {d["doc_id"]: d for d in load(SEG)}
    for pid, n in (("ZAY-0062", 7), ("ZAY-0063", 13), ("ZAY-0091", 3), ("ZAY-0092", 3)):
        assert [b["type"] for b in docs[pid]["boundaries"]] == ["bayt"] * n


@needs
def test_shatrayn_bayt_ends_with_its_ajuz():
    d = next(d for d in load(SEG) if d["doc_id"] == "MIT-0016")
    types = [b["type"] for b in d["boundaries"]]
    assert types[:4] == ["hemistich", "hemistich", "bayt", "hemistich"]
    assert d["boundaries"][1]["offset"] == d["boundaries"][2]["offset"]
