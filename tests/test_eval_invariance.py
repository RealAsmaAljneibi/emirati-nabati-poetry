"""EVALUATION_PROTOCOL §8: behavioural tests that need the gold (skipped without data/). No verse is printed."""
import os, random, sys
import pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "pipeline", "eval"))
needs = pytest.mark.skipif(not os.path.exists("data/ds03/owner/prosodic_emirati_pronunciation.xlsx"), reason="needs the owner workbook")


@needs
def test_scan_of_a_line_does_not_depend_on_the_order_of_the_verse_lines():
    import lib
    from emirati_poetry.wazn import engine
    corpus = lib.load_corpus(); lib.attach_gold_verdicts(corpus)
    pid = sorted({r["poem_id"] for r in corpus.values()})[3]
    rs, lines = lib.poem_lines(corpus, pid)
    base = {l["id"]: engine.scan_line(l)["khalili"] for l in lines}
    shuffled = list(lines); random.Random(1).shuffle(shuffled)
    assert {l["id"]: engine.scan_line(l)["khalili"] for l in shuffled} == base


@needs
def test_poem_scan_is_stable_under_shuffled_input_order_but_rhyme_follows_the_classes():
    import lib
    from emirati_poetry.wazn import engine
    corpus = lib.load_corpus(); lib.attach_gold_verdicts(corpus)
    pid = sorted({r["poem_id"] for r in corpus.values()})[5]
    rs, lines = lib.poem_lines(corpus, pid)
    a = engine.scan_poem(pid, lines, rs[0]["verse_structure"])
    shuffled = list(lines); random.Random(2).shuffle(shuffled)
    b = engine.scan_poem(pid, shuffled, rs[0]["verse_structure"])
    va = {l["hemistich_id"]: (l["verdict"]["wazn"], l["verdict"]["qafiya"]) for l in a["lines"]}
    vb = {l["hemistich_id"]: (l["verdict"]["wazn"], l["verdict"]["qafiya"]) for l in b["lines"]}
    assert va == vb
    # exchanging the sadr / ajuz positions of every line changes the classes, so the rhyme check is not blind to position
    swapped = [{**l, "position": "ajuz" if l["position"] == "sadr" else "sadr"} for l in lines]
    c = engine.scan_poem(pid, swapped, rs[0]["verse_structure"])
    assert {l["hemistich_id"]: l["class"] for l in c["lines"]} != {l["hemistich_id"]: l["class"] for l in a["lines"]}


def test_letter_order_is_visible_to_the_character_model():
    import crf_baseline as cb
    row = {"letters": [(i, ch, 0) for i, ch in enumerate("ابتثجح")]}
    rev = {"letters": [(i, ch, 0) for i, ch in enumerate(reversed("ابتثجح"))]}
    assert cb.feats(row) != cb.feats(rev)
