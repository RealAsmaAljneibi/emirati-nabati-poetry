#!/usr/bin/env python3
"""
gold_validity.py - T2/T8: the Expert Rules as a validity checker over ALL gold readings. Lists every gold line that violates a rule,
by hemistich id only (no verse). Changes nothing. Rules checked on the full reading: R1, R2, F1 (engine phonotactics).
Informational (not violations by themselves, because the expert says some words follow the owner's own reading): the same printed word read
more than one way inside one poem.
Writes results/gold_validity.md.
"""
import collections, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import lib, report


def main():
    corpus = lib.load_corpus()
    flagged = collections.defaultdict(list)
    for r in corpus.values():
        for f in lib.reading_flags(r["reading"], r["original"]):
            flagged[f].append(r["hid"])
    anyf = sorted({h for v in flagged.values() for h in v})
    by_split = collections.Counter(corpus[h]["split"] for h in anyf)
    L = ["# Gold validity under the Expert Rules", "",
         "Every confirmed gold reading is run through the engine's phonotactics (R1: at most two moving letters in a row; R2: two sākins only at the end of a "
         "word or shaṭr; F1: a shaṭr ends on a moving letter). **Nothing is changed**; these are flags for the owner.", "",
         f"Lines checked: {len(corpus)}. Lines with at least one flag: **{len(anyf)}** (train {by_split['train']}, val {by_split['val']}, test {by_split['test']}).", "",
         "| rule | lines |", "|---|---|"]
    L += [f"| {k} | {len(flagged[k])} |" for k in ("R1", "R2", "F1")]
    L += ["", "## Flagged lines by id", ""]
    for k in ("R1", "R2", "F1"):
        L.append(f"- **{k}** ({len(flagged[k])}): " + (", ".join(sorted(flagged[k])) or "none"))
    # same word, different readings inside one poem (informational)
    words = collections.defaultdict(lambda: collections.defaultdict(set))
    for r in corpus.values():
        ow, rw = r["original"].split(), lib.norm(r["reading"]).split()
        if len(ow) == len(rw):
            for a, b in zip(ow, rw):
                key = "".join(c for c in a if lib.is_letter(c) and c != "ـ")
                words[r["poem_id"]][key].add(b)
    multi = {p: sum(len(v) > 1 for v in w.values()) for p, w in words.items()}
    L += ["", "## Informational: one printed word, several readings inside one poem",
          "", "Counted only on lines where the printed and read word counts agree. Variable-length particles and C1aC2C3 / guttural-radical words are expected to differ "
          "(the expert says they take the owner's own reading), so this is not a violation count.", "",
          f"Poems with at least one such word: {sum(1 for v in multi.values() if v)} of {len(multi)}; word types affected in total: {sum(multi.values())}."]
    print(report.write("gold_validity.md", "\n".join(L)))


if __name__ == "__main__":
    main()
