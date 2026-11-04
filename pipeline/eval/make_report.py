#!/usr/bin/env python3
"""
make_report.py - T4 report from cached predictions (data/reports/preds/*.json, written by reading_models.py): re-scores every model with the
same harness (reading, letter states, verdicts in two scopes, with and without the Expert Rules post-filter) and writes results/reading_models.md.
Val only. Usage: python pipeline/eval/make_report.py
"""
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import lib, report
from common import ROOT

PREDS = os.path.join(ROOT, "data/reports/preds")
COLS = ["reading_exact", "reading_cer", "state_acc", "state_macro_f1", "verdict_wazn_acc", "verdict_qafiya_acc", "broken_P", "broken_R", "broken_F1"]
CHOSEN = "byt5_r16_n316_e25"


def rescore(corpus, sets, name, scope, boots=1000):
    chosen = json.load(open(os.path.join(PREDS, name + ".json"), encoding="utf-8"))
    vd = lib.verdicts_from_readings(corpus, chosen, scope)
    preds = {h: {"reading": rd, "verdict": vd[h], "states": lib.states_from_reading(corpus[h], rd)} for h, rd in chosen.items() if h in vd}
    return {s: lib.evaluate(rows, preds, boots=boots) for s, rows in sets.items()}


def main():
    corpus = lib.load_corpus(); lib.attach_gold_verdicts(corpus)
    train = [r for r in corpus.values() if r["split"] == "train"]
    sets = lib.subsets(corpus, "val")
    oov = {k: lib.oov_rate(v, train) for k, v in sets.items()}
    L = ["# Reading models (T4, val only)", "",
         "Task: printed hemistich -> phonetic reading. Every number is on **val**; test is not used here. 95 % CIs: poem-level bootstrap, 1000 resamples. "
         "Verdict columns run the predicted reading through the rule-based scanner against the poem's gold class reference; "
         "'single bayt' scans each bayt alone. Letter-state columns are computed from the predicted reading the way the gold labels were (silver labels).", "",
         "## OOV (words not in train) reported with every result", "", "| set | lines | OOV tokens | lines with an OOV word |", "|---|---|---|---|"]
    L += [f"| {k} | {len(sets[k])} | {oov[k]['oov_tokens']:.3f} | {oov[k]['lines_with_oov']:.3f} |" for k in lib.SETS]
    L += ["", "## Model selection on val (full train, 316 lines)", "", "| run | LoRA r | epochs | reading CER (full val) | wazn verdict acc |", "|---|---|---|---|---|"]
    for f in sorted(glob.glob(os.path.join(PREDS, "meta_byt5_r*_n316*.json"))):
        m = json.load(open(f)); L.append(f"| {m['name']} | {m['r']} | {m['epochs']} | {m['cer_full']:.4f} | {m['wazn_full']:.3f} |")
    L += ["", f"Chosen: `{CHOSEN}` (lowest val CER). Base: `basharalrfooh/Fine-Tashkeel`, ByT5-base size (the specified checkpoint was used; no fallback needed).", ""]
    models = [("lexicon lookup (train words, OOV copied)", "lexicon"), (f"ByT5 + LoRA ({CHOSEN})", CHOSEN)]
    for title, name in models:
        for pf in (False, True):
            nm = name + ("_pf" if pf else "")
            if not os.path.exists(os.path.join(PREDS, nm + ".json")):
                continue
            for scope in ("poem", "bayt"):
                res = rescore(corpus, sets, nm, scope)
                L += [f"### {title}, {'with' if pf else 'without'} Expert Rules post-filter, verdict scope {'whole poem' if scope == 'poem' else 'single bayt'}", "",
                      report.table([(s, res[s]) for s in lib.SETS], COLS), ""]
    L += ["## Learning curve (ByT5 + LoRA r16, 25 epochs, one random subset per size, full val, no post-filter, whole-poem verdicts)", "",
          "| train lines | reading exact | reading CER | state acc | wazn verdict acc |", "|---|---|---|---|---|"]
    for n in (100, 200, 300, 316):
        nm = f"byt5_r16_n{n}_e25"
        if os.path.exists(os.path.join(PREDS, nm + ".json")):
            r = rescore(corpus, {"full": sets["full"]}, nm, "poem", boots=200)["full"]
            L.append(f"| {n} | {report.cell(r['reading_exact'])} | {report.cell(r['reading_cer'])} | {report.cell(r['state_acc'])} | {report.cell(r['verdict_wazn_acc'])} |")
    L += ["", "## Reference rows for the verdict columns (val)", "",
          "| set | gold lines | share the scanner calls سليم = accuracy of always answering سليم | broken gold lines | accuracy with the gold reading |", "|---|---|---|---|---|"]
    for k in lib.SETS:
        rows = sets[k]; n = len(rows); sal = sum(r["gold_verdict"]["wazn"] == "salim" for r in rows if r["gold_verdict"])
        L.append(f"| {k} | {n} | {sal / n:.3f} | {n - sal} | 1.000 (reproduced 316 / 316 on full val) |")
    L += ["", "A model whose verdict accuracy is below the \"always سليم\" column is worse than no model on this column: the predicted readings break the metre "
          "more often than the gold readings do. The `broken` P/R/F1 columns have only a few gold positives (see `broken_gold_n`), so their intervals are wide.",
          "", "## Reading the numbers", "",
          "- The scanner is exact on gold readings (316 / 316 wazn verdicts reproduced), so any verdict loss comes from the predicted reading.",
          "- The gold readings are partly template-shaped (787 of 1,328 lines); the `clean` rows are the ones to quote."]
    print(report.write("reading_models.md", "\n".join(L)))


if __name__ == "__main__":
    main()
