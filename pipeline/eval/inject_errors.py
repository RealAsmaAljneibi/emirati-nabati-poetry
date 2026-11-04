#!/usr/bin/env python3
"""
inject_errors.py - T6: rhythm error detection slice on VAL.
Sources: val lines whose gold verdict is wazn = salim (clean controls). For each source line, one variant per error type, made on the gold
reading (a COPY; the gold is never touched): swap_harakah (one short vowel / sukun replaced by a different one), drop_letter (one letter
with its marks removed), swap_word (one word replaced by a word of another line of the same poem). The rule-based scanner then judges the
variants against the poem's gold class reference. Detection = wazn != salim. Positives = injected variants, negatives = the unmodified
controls. Also reports the real flagged gold lines (kasr / review) the scanner marks. Writes results/error_injection.md and the variants to
data/ds03/tables/injected_errors.jsonl (derived table, git-ignored).
"""
import collections, json, os, random, sys
sys.path.insert(0, os.path.dirname(__file__))
import lib, report
from common import ROOT
from emirati_poetry.wazn import khalili

HARAKAT = ["َ", "ُ", "ِ", "ْ"]
MARKS = set(HARAKAT) | {"ّ", "ً", "ٌ", "ٍ"}


def swap_harakah(rd, rng, pool):
    idx = [i for i, c in enumerate(rd) if c in HARAKAT]
    if not idx:
        return None
    i = rng.choice(idx)
    return rd[:i] + rng.choice([h for h in HARAKAT if h != rd[i]]) + rd[i + 1:]


def drop_letter(rd, rng, pool):
    idx = [i for i, c in enumerate(rd) if lib.is_letter(c) and c != "ـ"]
    if len(idx) < 4:
        return None
    i = rng.choice(idx); j = i + 1
    while j < len(rd) and rd[j] in MARKS:
        j += 1
    return rd[:i] + rd[j:]


def swap_word(rd, rng, pool):
    ws = rd.split()
    if len(ws) < 2 or not pool:
        return None
    k = rng.randrange(len(ws)); new = rng.choice(pool)
    if new == ws[k]:
        return None
    ws[k] = new
    return " ".join(ws)


TYPES = {"swap_harakah": swap_harakah, "drop_letter": drop_letter, "swap_word": swap_word}


def khal(rd):
    r = khalili.scan_symbols(rd)
    return r["khalili"] if r else None


def main():
    corpus = lib.load_corpus(); lib.attach_gold_verdicts(corpus)
    val = [r for r in corpus.values() if r["split"] == "val" and r["gold_verdict"]]
    src = [r for r in val if r["gold_verdict"]["wazn"] == "salim"]
    rng = random.Random(11)
    pools = collections.defaultdict(list)
    for r in val:
        pools[r["poem_id"]] += [w for w in lib.norm(r["reading"]).split()]
    variants = {t: {} for t in TYPES}
    for r in src:
        base = lib.norm(r["reading"])
        for t, f in TYPES.items():
            v = f(base, rng, pools[r["poem_id"]])
            if v and v != base:
                variants[t][r["hid"]] = v
    ctrl = lib.verdicts_from_readings(corpus, {r["hid"]: lib.norm(r["reading"]) for r in src}, "poem")
    rows, recs = [], []
    allv = {}
    for t, vs in variants.items():
        vd = lib.verdicts_from_readings(corpus, vs, "poem")
        tp = sum(vd[h]["wazn"] != "salim" for h in vs); fn = len(vs) - tp
        fp = sum(ctrl[h]["wazn"] != "salim" for h in vs); tn = len(vs) - fp
        chg = [h for h in vs if khal(vs[h]) != khal(lib.norm(corpus[h]["reading"]))]
        tpc = sum(vd[h]["wazn"] != "salim" for h in chg)
        p, rc, f = lib.prf(tp, fp, fn)
        rows.append((t, len(vs), tp, fn, fp, p, rc, f, len(chg), tpc / max(1, len(chg))))
        for h in vs:
            recs.append({"hemistich_id": h, "error_type": t, "reading": vs[h], "detected": vd[h]["wazn"] != "salim", "changes_khalili": h in chg})
    with open(os.path.join(ROOT, "data/ds03/tables/injected_errors.jsonl"), "w", encoding="utf-8") as f:
        for r in recs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    tot = [sum(r[i] for r in rows) for i in (1, 2, 3, 4)]
    p, rc, f = lib.prf(tot[1], tot[3], tot[2])
    real = [r for r in val if r["gold_verdict"]["wazn"] != "salim"]
    rdet = lib.verdicts_from_readings(corpus, {r["hid"]: r["reading"] for r in real}, "poem")
    L = ["# Rhythm error detection (T6, val)", "",
         f"Controls: {len(src)} val lines the scanner calls سليم. One variant per line and error type, made on a copy of the reading with seed 11. "
         "Detection means the scanner's wazn verdict is not سليم. Precision counts a control as a false positive when the unmodified line is itself flagged "
         "(zero by construction here, because the controls are سليم); so P is 1.0 whenever anything is detected, and the informative numbers are recall and the split by "
         "whether the injection changed the Khalīlī string at all.", "",
         "| error type | variants | detected | missed | false pos. | P | R | F1 | variants that change the Khalīlī string | recall on those |", "|---|---|---|---|---|---|---|---|---|---|"]
    L += [f"| {t} | {n} | {tp} | {fn} | {fp} | {p:.3f} | {rc:.3f} | {f:.3f} | {nc} | {rcc:.3f} |" for t, n, tp, fn, fp, p, rc, f, nc, rcc in rows]
    L += [f"| **all** | {tot[0]} | {tot[1]} | {tot[2]} | {tot[3]} | {p:.3f} | {rc:.3f} | {f:.3f} | | |", "",
          "A vowel-quality swap (fatha, damma, kasra among themselves) does not change moving / still letters, so a rhythm scanner cannot see it by design; "
          "that is why recall on swap_harakah is bounded by the share of swaps that flip a vowel to sukun or back.", "",
          "## Real flagged lines (val)", "",
          f"The val gold has {len(real)} lines the scanner does not call سليم (kasr or review). The scanner flags {sum(rdet[r['hid']]['wazn'] != 'salim' for r in real)} of them, "
          "which holds by construction: these verdicts come from the same scanner. This row is a consistency check, not independent evidence of detection quality. "
          "Whether each such line is a real error or an allowed Nabati variant is for Bu Nasser and the owner."]
    print(report.write("error_injection.md", "\n".join(L)))


if __name__ == "__main__":
    main()
