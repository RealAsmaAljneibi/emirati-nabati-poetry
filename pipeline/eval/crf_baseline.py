#!/usr/bin/env python3
"""
crf_baseline.py - T3: feature CRF (sklearn_crfsuite) for letter states over the printed hemistich.
Features: letter, +-2 neighbours, is-long-vowel, position in word, word position in hemistich (+ a variant with the whole word).
Learning curve 100/200/300/all train lines (nested random subsets, 3 seeds), evaluated on VAL only. Expert Rules post-filter
(constrained decoding over R1/R2/F1) reported with and without. Labels = data/ds03/tables/letters.jsonl (silver by construction).
Usage: python pipeline/eval/crf_baseline.py  -> results/crf_letter_states.md, results/crf_model_val.json (val predictions)
"""
import collections, json, math, random, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import lib, report
from common import ROOT
import sklearn_crfsuite

LONG = set("اويى")


def feats(row, with_word=False):
    ls = row["letters"]; n = len(ls)
    words = collections.defaultdict(list)
    for k, (_, ch, w) in enumerate(ls):
        words[w].append(k)
    nw = len(words)
    out = []
    for k, (_, ch, w) in enumerate(ls):
        pos = words[w].index(k); wl = len(words[w])
        f = {"bias": 1.0, "c": ch, "long": ch in LONG, "pos_in_word": min(pos, 6), "pos_from_end": min(wl - 1 - pos, 6),
             "word_pos": min(w, 8), "word_pos_from_end": min(nw - 1 - w, 8), "word_len": min(wl, 8)}
        for d in (-2, -1, 1, 2):
            j = k + d
            f[f"c{d:+d}"] = ls[j][1] if 0 <= j < n else "<pad>"
            f[f"long{d:+d}"] = (ls[j][1] in LONG) if 0 <= j < n else False
            if 0 <= j < n and ls[j][2] != w:
                f[f"c{d:+d}_other_word"] = True
        f["c-1c"] = f["c-1"] + ch; f["cc+1"] = ch + f["c+1"]
        if with_word:
            f["word"] = "".join(ls[j][1] for j in words[w])
        out.append(f)
    return out


def fit(train, with_word, c1=0.1, c2=0.1):
    crf = sklearn_crfsuite.CRF(algorithm="lbfgs", c1=c1, c2=c2, max_iterations=150, all_possible_transitions=True)
    tr = [r for r in train if r["states"] and None not in r["states"]]
    crf.fit([feats(r, with_word) for r in tr], [r["states"] for r in tr])
    return crf


def predict(crf, rows, with_word, constrained):
    out = {}
    X = [feats(r, with_word) for r in rows]
    if not constrained:
        for r, p in zip(rows, crf.predict(X)):
            out[r["hid"]] = {"states": list(p)}
        return out
    for r, marg in zip(rows, crf.predict_marginals(X)):
        lp = [{s: math.log(max(m.get(s, 0.0), 1e-9)) for s in lib.STATES} for m in marg]
        out[r["hid"]] = {"states": lib.constrained_decode(r["letters"], lp)}
    return out


def main():
    corpus = lib.load_corpus(); lib.attach_gold_verdicts(corpus)
    train = [r for r in corpus.values() if r["split"] == "train"]
    sets = lib.subsets(corpus, "val")
    L = ["# CRF baseline: letter states (T3)", "",
         "Model: `sklearn_crfsuite` linear-chain CRF over the letters of the printed hemistich. Evaluated on **val** only (test untouched). "
         "Macro-F1 is over silent, sakin and moving; `doubled` occurs once in val and is shown separately. Labels are the engine's letter states aligned to the printed letters (`letters.jsonl`); `silent` also covers any printed letter the "
         "alignment could not map to the reading, so these labels are silver, not hand-annotated. 95 % CIs: poem-level bootstrap, 1000 resamples.", ""]
    oov = {k: lib.oov_rate(v, train) for k, v in sets.items()}
    L += ["## OOV (words not in train)", "", "| set | lines | OOV tokens | lines with an OOV word |", "|---|---|---|---|"]
    L += [f"| {k} | {len(sets[k])} | {oov[k]['oov_tokens']:.3f} | {oov[k]['lines_with_oov']:.3f} |" for k in lib.SETS]
    sel = {}
    for ww in (False, True):
        name = "spec features + whole word" if ww else "spec features"
        L += ["", f"## Learning curve, {name} (val, unconstrained; mean of 3 seeds, full-val numbers)", "",
              "| train lines | state acc | macro-F1 | F1 silent | F1 sakin | F1 moving |", "|---|---|---|---|---|---|"]
        for n in (100, 200, 300, len(train)):
            ms = []
            for seed in ((1, 2, 3) if n < len(train) else (1,)):
                sub = random.Random(seed).sample(train, n)
                crf = fit(sub, ww)
                ms.append(lib.evaluate(sets["full"], predict(crf, sets["full"], ww, False), boots=1))
            avg = lambda k: sum(m[k][0] for m in ms) / len(ms)
            L.append(f"| {n} | {avg('state_acc'):.3f} | {avg('state_macro_f1'):.3f} | {avg('f1_silent'):.3f} | {avg('f1_sakin'):.3f} | {avg('f1_moving'):.3f} |")
        sel[ww] = None
    # regularisation chosen on val with the full train set
    best = None
    for ww in (False, True):
        for c1, c2 in ((0.05, 0.05), (0.1, 0.1), (0.3, 0.1), (0.1, 0.3)):
            crf = fit(train, ww, c1, c2)
            acc = lib.evaluate(sets["full"], predict(crf, sets["full"], ww, False), boots=1)["state_macro_f1"][0]
            if best is None or acc > best[0]:
                best = (acc, ww, c1, c2, crf)
    _, ww, c1, c2, crf = best
    L += ["", f"## Chosen on val: whole-word feature = {ww}, c1 = {c1}, c2 = {c2} (macro-F1 {best[0]:.3f})", ""]
    cols = ["state_acc", "state_macro_f1", "f1_silent", "f1_sakin", "f1_moving", "f1_doubled"]
    for constrained in (False, True):
        pr = {}
        rows = []
        for k in lib.SETS:
            pr[k] = predict(crf, sets[k], ww, constrained)
            rows.append((k, lib.evaluate(sets[k], pr[k])))
        L += [f"### {'With' if constrained else 'Without'} the Expert Rules post-filter (R1 / R2 / F1 constrained decoding)", "", report.table(rows, cols), ""]
        viol = sum(not lib.valid_sequence(r["letters"], pr["full"][r["hid"]]["states"]) for r in sets["full"])
        L += [f"Val lines whose predicted state sequence has an R1/R2/F1 flag: {viol} of {len(sets['full'])}.", ""]
        if not constrained:
            json.dump({k: v["states"] for k, v in pr["full"].items()}, open(os.path.join(ROOT, "results/crf_model_val.json"), "w"))
    gold_viol = sum(not lib.valid_sequence(r["letters"], r["states"]) for r in sets["full"] if r["states"])
    L += ["## Why the post-filter is approximate here", "",
          f"The Expert Rules apply to the Khalīlī string of the whole reading, which includes sounds the printed text does not have (helping vowels, "
          f"doubled letters, inserted madd). A state sequence over printed letters only is a partial view: **{gold_viol} of {len(sets['full'])} gold val lines "
          "already show an R1/R2/F1 flag in that view**. The constrained decoder therefore forces some gold-correct predictions to change; the with/without "
          "rows measure exactly that cost. The same rules are applied exactly (on the full reading) in the reading-model post-filter, where this problem does not arise.", "",
          "States-only models cannot be pushed through the scanner honestly: realising the *gold* states as a reading reproduces the gold wazn verdict on only "
          "125 of 316 val lines, so no verdict column is reported for the CRF."]
    print(report.write("crf_letter_states.md", "\n".join(L)))


if __name__ == "__main__":
    main()
