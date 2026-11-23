"""folds: written once, disjoint, development poems only, no test text shared (needs data/)"""
import os, sys, pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "pipeline", "eval"))
needs = pytest.mark.skipif(not os.path.exists("data/ds03/tables/folds.csv"), reason="run pipeline/eval/folds.py --write")


@needs
def test_folds_are_disjoint_and_exclude_test():
    import lib, folds as F
    corpus = lib.load_corpus()
    folds = F.load(corpus)                       # runs the hygiene asserts
    assert len(set(folds.values())) == 5
    dev = {r["poem_id"] for r in corpus.values() if r["split"] != "test"}
    assert set(folds) == dev
    tr, ho = F.fold_rows(corpus, folds, 2)
    assert not {r["poem_id"] for r in tr} & {r["poem_id"] for r in ho}
    assert len(tr) + len(ho) == sum(1 for r in corpus.values() if r["split"] != "test")


def test_build_balances_lines():
    import folds as F, collections
    corpus = {f"h{i}": {"poem_id": f"P{i // 10}", "split": "train", "original": str(i)} for i in range(200)}
    F.poet_of = lambda c: {f"P{i}": f"poet{i % 3}" for i in range(20)}
    f = F.build(corpus)
    sizes = collections.Counter()
    for p, k in f.items():
        sizes[k] += 10
    assert max(sizes.values()) - min(sizes.values()) <= 20
