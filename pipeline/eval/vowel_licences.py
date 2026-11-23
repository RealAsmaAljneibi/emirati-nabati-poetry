"""vowel_licences.py - learns which edge vowel letters the owner's readings add or drop relative to the print (development pool only);
writes results/vowel_licences.md. The metric in letters.py uses the licensed pairs. Rule zero: the readings are only read."""
import collections, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import lib, letters as L
from common import ROOT

MIN = 10


def licensed():
    corpus = lib.load_corpus()
    pairs = [(r["original"], r["reading"]) for r in corpus.values() if r["split"] != "test" and r["reading"]]
    cnt, lic = L.learn(pairs, MIN)
    return corpus, pairs, cnt, lic


def main():
    corpus, pairs, cnt, lic = licensed()
    expo = collections.Counter()
    for p, _ in pairs:
        for c, pos, _ in L.chars(p):
            if c in L.VOWELS and pos in L.EDGE: expo[(c, pos)] += 1
    rows = sorted({(l, p) for (l, p, _) in cnt})
    T = ["# Vowel letters added or dropped at word edges (learnt from the owner's readings)", "",
         f"Development pool only (train + val, {len(pairs)} lines). For each long-vowel letter at the start or end of a word, how often the owner's reading drops it (relative to the printed text) or adds it. "
         f"A (letter, position) pair is **licensed** when it happens at least {MIN} times in total; the reading metric then treats adding or dropping that letter there as free. "
         "Mid-word vowel changes are never free. Printed letters per position: how many such letters the print has.", "",
         "| letter | position | dropped | added | printed letters there | licensed |", "|---|---|---|---|---|---|"]
    for l, p in rows:
        T.append(f"| {l} | {p} | {cnt[(l, p, 'dropped')]} | {cnt[(l, p, 'added')]} | {expo[(l, p)]} | {'yes' if (l, p) in lic else 'no'} |")
    T += ["", f"Licensed pairs: {sorted(lic)}", ""]
    out = os.path.join(ROOT, "results/vowel_licences.md"); open(out, "w", encoding="utf-8").write("\n".join(T)); print(out)


if __name__ == "__main__":
    main()
