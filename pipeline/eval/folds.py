#!/usr/bin/env python3
"""
folds.py - the 5 poem-level folds over the development pool (train + val poems), EVALUATION_PROTOCOL §1.
Written ONCE to data/ds03/tables/folds.csv (seed 1) and frozen with the gold at the re-freeze; refuses to overwrite unless --force
(and --force backs the old file up to data/backup/). Test poems are never in a fold. The hygiene asserts run on every import of `load()`.
Usage: python pipeline/eval/folds.py [--write] [--force]
"""
import argparse, collections, csv, os, random, shutil, sys, time
sys.path.insert(0, os.path.dirname(__file__))
import lib
from common import ROOT

PATH = os.path.join(ROOT, "data/ds03/tables/folds.csv")
K = 5


def poet_of(corpus):
    from poet_disjoint_slice_shim import keyer
    key = keyer()
    poems = {p["poem_id"]: p for p in lib.rj("data/ds01/export/poems.jsonl")}
    return {pid: key(poems[pid]["poet"]) for pid in {r["poem_id"] for r in corpus.values()}}


def build(corpus, k=K, seed=1):
    """greedy balanced assignment: poems by line count (largest first, ties shuffled by seed) to the fold with the fewest lines;
    among folds within 25 % of the smallest, prefer the one that has the fewest poems of the same poet."""
    dev = collections.Counter(r["poem_id"] for r in corpus.values() if r["split"] in ("train", "val"))
    poet = poet_of(corpus)
    rng = random.Random(seed)
    poems = sorted(dev, key=lambda p: (-dev[p], rng.random()))
    lines, same = [0] * k, [collections.Counter() for _ in range(k)]
    out = {}
    for p in poems:
        lo = min(lines)
        cand = [f for f in range(k) if lines[f] <= lo * 1.25 + 8]
        f = min(cand, key=lambda f: (same[f][poet[p]], lines[f], f))
        out[p] = f; lines[f] += dev[p]; same[f][poet[p]] += 1
    return out


def check(folds, corpus, k=K):
    """hygiene asserts (items 37, 66): disjoint folds, no test poem, every development poem placed, no text shared across a fold and test"""
    dev = {r["poem_id"] for r in corpus.values() if r["split"] in ("train", "val")}
    test = {r["poem_id"] for r in corpus.values() if r["split"] == "test"}
    assert set(folds) == dev, "folds must cover exactly the development poems"
    assert not set(folds) & test, "a test poem is in a fold"
    assert set(folds.values()) == set(range(k)), "an empty fold"
    seen = {}
    for r in corpus.values():
        if r["split"] == "test":
            seen.setdefault(lib.norm(r["original"]), set()).add("test")
    leaks = [r["hid"] for r in corpus.values() if r["split"] != "test" and "test" in seen.get(lib.norm(r["original"]), ())]
    assert not leaks, f"{len(leaks)} development lines have the same text as a test line"
    return True


def load(corpus=None):
    if not os.path.exists(PATH):
        raise SystemExit("data/ds03/tables/folds.csv does not exist: run pipeline/eval/folds.py --write once")
    folds = {r["poem_id"]: int(r["fold"]) for r in csv.DictReader(open(PATH, encoding="utf-8"))}
    if corpus is not None:
        check(folds, corpus)
    return folds


def fold_rows(corpus, folds, f):
    """-> (train rows, held-out rows) for fold f"""
    tr = [r for r in corpus.values() if r["split"] in ("train", "val") and folds[r["poem_id"]] != f]
    ho = [r for r in corpus.values() if r["split"] in ("train", "val") and folds[r["poem_id"]] == f]
    return tr, ho


def summary(corpus, folds):
    poet = poet_of(corpus)
    L = ["| fold | poems | lines | broken lines | clean lines | poets |", "|---|---|---|---|---|---|"]
    for f in range(K):
        rs = [r for r in corpus.values() if r["split"] in ("train", "val") and folds[r["poem_id"]] == f]
        L.append(f"| {f} | {len({r['poem_id'] for r in rs})} | {len(rs)} | {sum(1 for r in rs if r.get('gold_verdict') and r['gold_verdict']['wazn'] != 'salim')} | "
                 f"{sum(r['clean'] for r in rs)} | {len({poet[r['poem_id']] for r in rs})} |")
    return "\n".join(L)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--write", action="store_true"); ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    corpus = lib.load_corpus(); lib.attach_gold_verdicts(corpus)
    if a.write:
        if os.path.exists(PATH):
            if not a.force:
                raise SystemExit("folds.csv exists and is frozen; use --force only with Asma's go-ahead")
            os.makedirs(os.path.join(ROOT, "data/backup"), exist_ok=True)
            shutil.copy(PATH, os.path.join(ROOT, "data/backup", f"folds_{time.strftime('%Y%m%d_%H%M%S')}.csv"))
        folds = build(corpus); check(folds, corpus)
        with open(PATH, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh); w.writerow(["poem_id", "fold"])
            for p in sorted(folds):
                w.writerow([p, folds[p]])
        print("written", PATH)
    folds = load(corpus)
    print(summary(corpus, folds))
