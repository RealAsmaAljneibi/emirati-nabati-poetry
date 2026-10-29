import pytest

from emirati_poetry.mining import mine_cues, mine_formulaic
from emirati_poetry.normalise.document import Doc, Hemistich


def row(title, lt, split="train"):
    return {"title": title, "link_type": lt, "split": split}


def test_cues_counted_against_unlinked_titles():
    rows = [row("ابج دهو", "maradda"), row("ابج زحط", "mushakah"), row("كلم ابج", None), row("كلم نسع", None)]
    out = {c["word"]: c for c in mine_cues(rows)}
    assert out["ابج"]["in_linked_titles"] == 2 and out["ابج"]["in_other_titles"] == 1
    assert "كلم" not in out  # never in a linked title


def test_test_split_is_refused():
    with pytest.raises(ValueError):
        mine_cues([row("ابج", "maradda", "test")])
    d = Doc("P1", [Hemistich("P1_1", "ابج", "sadr")], {"poet": "x", "split": "test"})
    with pytest.raises(ValueError):
        mine_formulaic({"P1": d})


def test_formulaic_needs_distinct_poets():
    cfg = None
    docs = {f"P{i}": Doc(f"P{i}", [Hemistich(f"P{i}_1", "سلكم دنفر هزقب", "sadr")], {"poet": f"p{i % 2}", "split": "train"}) for i in range(6)}
    assert mine_formulaic(docs, cfg, min_poets=2)[0]["distinct_poets"] == 2
    assert mine_formulaic(docs, cfg, min_poets=3) == []
