import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "pipeline"))
import ds03_lexicon as L


def test_align_one_to_one_join_and_split():
    assert L.align(["بجد", "هوز"], ["بَجَدْ", "هُوزْ"]) == [(0, 1, 0, 1), (1, 2, 1, 2)]
    assert L.align(["بجد", "هوز"], ["بَجَدْهُوزْ"]) == [(0, 2, 0, 1)]          # the owner joined two words
    assert L.align(["بجدهوز"], ["بَجَدْ", "هُوزْ"]) == [(0, 1, 0, 2)]          # the owner split one


def test_lookup_needs_a_form_and_uses_context():
    lex = {"بجد": {"all": L.collections.Counter({"بَجَدْ": 2, "بِجِدْ": 1}),
                   "ctx": {("start", "other"): L.collections.Counter({"بِجِدْ": 1})}}}
    assert L.lookup(lex, ["بجد", "هوز"], 0)[0] == "بِجِدْ"        # the context entry wins
    assert L.lookup(lex, ["هوز", "بجد", "هوز"], 1)[0] == "بَجَدْ"  # no entry for this context: overall majority
    assert L.lookup(lex, ["هوز"], 0) is None


def test_prep_only_auto_fills_frequent_stable_forms():
    lex = {"بجد": {"all": L.collections.Counter({"بَجَدْ": 1}), "ctx": {}}}
    assert L.prep({"x": {"orig": "بجد"}}, lex)["x"][0]["form"] is None   # seen once: a hint, not an answer
