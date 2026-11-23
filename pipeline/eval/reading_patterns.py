"""reading_patterns.py - what the owner's readings do, counted on the development pool (train + val): mark stability of repeated words, and which letters the reading
drops or adds relative to the print, with their context. Letter-level counts only (no verse). Writes results/reading_patterns.md; the penalty scheme in letters.py comes from it."""
import collections, os, sys, unicodedata
sys.path.insert(0, os.path.dirname(__file__))
import lib, letters as L
from common import ROOT


def main():
    corpus = lib.load_corpus()
    rows = [r for r in corpus.values() if r["split"] != "test" and r["reading"]]
    by = collections.defaultdict(list)
    for r in rows:
        for w in lib.norm(r["reading"]).split():
            ls, ms = [], []
            for ch in w:
                if lib.is_letter(ch) and ch != "ـ": ls.append(ch); ms.append("")
                elif ls and unicodedata.category(ch) == "Mn": ms[-1] += ch
            by["".join(ls)].append(["S" if "ْ" in m else "V" if m else "N" for m in ms])
    dis, tot = collections.Counter(), collections.Counter()
    for sk, X in by.items():
        if len(X) < 3: continue
        for i in range(len(sk)):
            pos = "last letter" if i == len(sk) - 1 else "first letter" if i == 0 else "inside"
            maj = collections.Counter(x[i] for x in X).most_common(1)[0][0]
            for x in X: tot[pos] += 1; dis[pos] += x[i] != maj
    mk = collections.Counter()
    for r in rows:
        for l, p, m in L.chars(r["reading"]): mk[("long-vowel letter" if l in L.VOWELS else "consonant", m)] += 1
    drop, add, exp, lines = collections.Counter(), collections.Counter(), collections.Counter(), 0
    for r in rows:
        rw, pw = lib.norm(r["reading"]).split(), lib.norm(r["original"]).split()
        if len(rw) != len(pw): continue
        lines += 1
        for a, b in zip(pw, rw):
            A, B = L.chars(a), L.chars(b)
            for x in A: exp[(x[0], x[1])] += 1
            for k, x, y in L._align(A, B):
                if k == "del": drop[(x[0], x[1])] += 1
                if k == "ins": add[(y[0], y[1])] += 1
    T = ["# What the owner's readings do (development pool)", "",
         "Counted on train + val only. Letter-level counts, no verse.", "",
         "## Marks", "", "| letter kind | sukun | vowel mark | no mark |", "|---|---|---|---|"]
    for kind in ("consonant", "long-vowel letter"):
        T.append(f"| {kind} | {mk[(kind,'S')]} | {mk[(kind,'V')]} | {mk[(kind,'N')]} |")
    T += ["", "Words written three or more times: share of letters whose mark class (sukun, vowel, none) differs from that word's usual one.", "",
          "| position | letters | differ |", "|---|---|---|"]
    for pos in ("first letter", "inside", "last letter"): T.append(f"| {pos} | {tot[pos]} | {dis[pos]/tot[pos]:.3f} |")
    T += ["", f"## Letters dropped or added against the print ({lines} lines with equal word counts)", "",
          "| letter | position | dropped | of printed | added |", "|---|---|---|---|---|"]
    keys = sorted(set(drop) | set(add), key=lambda k: -(drop[k] + add[k]))[:14]
    for k in keys: T.append(f"| {k[0]} | {k[1]} | {drop[k]} | {exp[k]} | {add[k]} |")
    T += ["", "Reading of the table (contexts counted in the analysis of 10 Nov 2026):", "",
          "- A word-start alif is dropped 82 % of the time, almost always before a lam (the article).",
          "- Article words (191; third letter a sun or moon letter). Moon letters (138): the lam is never dropped in the middle of a line. It is written on the end of the previous word with its sukun (71, the previous word's alif is dropped), or kept on its own word with a sukun after a vowelled previous letter (34). At the start of a line the article stays whole (8). Doubling never happens (1 case).",
          "- Sun letters (53): two readings. The lam is replaced by the doubled sun letter, first copy sukun, second a vowel, previous letter a vowel (14): the same metrical string as a lam. Or the lam is dropped and the previous word's last letter takes the sukun, the sun letter a vowel (27 on its own word, 5 with the lam on the previous word): one symbol fewer. Sun or moon only decides whether doubling is possible.",
          "- The 50 added last-letter lams are all the article lam of the next word moved onto the previous word; with spaces ignored this is no edit.",
          "- Last-letter mark variation among repeated words (33 cases): 3 before an article word, 20 before an ordinary consonant-initial word, 6 before a word starting with a vowel letter, 3 sukun to none, 1 at the end of a hemistich. So it is a per-line metrical choice, not a spelling habit.",
          "- An alif inside a word before a lam, after a consonant (prefix + article) is dropped 59 % of the time.",
          "- A letter written twice (a shadda spelled out) is the biggest group of additions; 178 of 258 have a shadda in the print.",
          "- A last-letter nun is added to tanwin words almost always (37 of 38 without a printed nun).",
          "", "## The penalty scheme that follows (letters.py)", "",
          "Principle: a spelling that keeps the Khalili string is free; a change that adds, removes or moves a metrical symbol is an error.", "",
          "| cost | letter added or dropped |", "|---|---|",
          "| 0 | edge long-vowel letters the owner often adds or drops (ruling 8); a doubled letter (shadda written out); the article's alif after a prefix; the article lam before a sun letter (lam and doubled letter are one sound) |",
          "| 1 | the article lam before a moon letter; a tanwin nun; any other letter |", "",
          "| cost | mark difference (gold vs model, same letter) |", "|---|---|",
          "| 0 | which vowel mark (fatha, damma, kasra, tanwin) |", "| 0.5 | an extra sukun on a moving letter; a vowel mark against no mark |", "| 1 | a gold sukun the model does not give, on any letter including the last |", "",
          "Not seen by the letter metric: a doubled letter reduced to one letter without a shadda (a missed gemination). The metrical edit distance catches it.", ""]
    out = os.path.join(ROOT, "results/reading_patterns.md"); open(out, "w", encoding="utf-8").write("\n".join(T)); print(out)


if __name__ == "__main__":
    main()
