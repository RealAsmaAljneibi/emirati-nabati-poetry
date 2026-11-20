#!/usr/bin/env python3
"""
final_test.py - the 5 Nov 2026 trial test evaluation (T8), archived in results/archive/test_trial_2026-11-05.md;
the reported test run is fold_runs.py --test + test_report.py (results/test_byt5.md). Kept for the record; do not re-run on test. Configurations are the ones chosen on val; nothing is tuned here.
Models are trained on TRAIN only. Reported on full test, poet-disjoint test, clean test, and each again without the 2 weak poems
(ZAY-0149, TAN-0045) where that applies. Usage: python pipeline/eval/final_test.py {crf|lexicon|byt5|report}
Run each of crf / lexicon / byt5 once; `report` re-scores cached predictions into results/archive/test_trial_2026-11-05.md.
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import lib, report, reading_models as rm, crf_baseline as cb
from common import ROOT

PREDS = rm.PREDS
TSETS = ["full", "full_minus_weak", "poet_disjoint", "clean", "clean_minus_weak"]
CRF_CFG = dict(with_word=False, c1=0.3, c2=0.1)         # chosen on val (results/crf_letter_states.md)
BYT5_CFG = dict(r=16, n=316, epochs=25, lr=3e-4, bs=8)  # chosen on val (results/reading_models.md)


def setup():
    corpus = lib.load_corpus(); lib.attach_gold_verdicts(corpus)
    train = [r for r in corpus.values() if r["split"] == "train"]
    return corpus, train, lib.subsets(corpus, "test")


def run_crf():
    corpus, train, sets = setup()
    crf = cb.fit(train, CRF_CFG["with_word"], CRF_CFG["c1"], CRF_CFG["c2"])
    for pf in (False, True):
        pr = cb.predict(crf, sets["full"], CRF_CFG["with_word"], pf)
        json.dump({h: v["states"] for h, v in pr.items()}, open(os.path.join(PREDS, f"TEST_crf{'_pf' if pf else ''}.json"), "w"))
    print("crf test predictions written")


def run_lexicon():
    corpus, train, sets = setup()
    lex = rm.build_lexicon(train)
    rm.score(sets, rm.lexicon_predict(lex, sets["full"]), corpus, "TEST_lexicon")


def run_byt5():
    rm.run_byt5(BYT5_CFG["r"], BYT5_CFG["n"], BYT5_CFG["epochs"], BYT5_CFG["lr"], BYT5_CFG["bs"], tag="TEST_byt5", split="test")


def rescore_reading(corpus, sets, name, scope="poem"):
    chosen = json.load(open(os.path.join(PREDS, name + ".json"), encoding="utf-8"))
    vd = lib.verdicts_from_readings(corpus, chosen, scope)
    preds = {h: {"reading": rd, "verdict": vd[h], "states": lib.states_from_reading(corpus[h], rd)} for h, rd in chosen.items() if h in vd}
    return {s: lib.evaluate(rows, preds) for s, rows in sets.items()}


def build_report():
    corpus, train, sets = setup()
    oov = {k: lib.oov_rate(v, train) for k, v in sets.items()}
    L = ["# Trial test evaluation, 5 Nov 2026 (archived)", "",
         "Archived trial, superseded by `results/test_byt5.md` (19 Nov 2026). This first pass used the gold of 5 Nov (before the freeze "
         "`ds03-freeze-2026-11-09`), models trained on the 316 train lines only, one seed, and the metric set of that date. It is kept as a record of the "
         "method's history and is not the reported result. The sets `full_minus_weak` and `clean_minus_weak` leave out two poems (ZAY-0149, TAN-0045). "
         "95 % intervals: poem-level bootstrap, sampling noise only.", "",
         "## OOV on test (words not in train)", "", "| set | lines | OOV tokens | lines with an OOV word |", "|---|---|---|---|"]
    L += [f"| {k} | {len(sets[k])} | {oov[k]['oov_tokens']:.3f} | {oov[k]['lines_with_oov']:.3f} |" for k in TSETS]
    cols = ["reading_exact", "reading_cer", "state_acc", "state_macro_f1", "verdict_wazn_acc", "verdict_qafiya_acc", "broken_P", "broken_R", "broken_F1"]
    for title, name in (("Lexicon lookup", "TEST_lexicon"), ("ByT5 + LoRA r16", "TEST_byt5")):
        for pf in (False, True):
            nm = name + ("_pf" if pf else "")
            if os.path.exists(os.path.join(PREDS, nm + ".json")):
                res = rescore_reading(corpus, sets, nm)
                L += ["", f"### {title}, {'with' if pf else 'without'} Expert Rules post-filter (whole-poem verdicts)", "", report.table([(s, res[s]) for s in TSETS], cols)]
    for pf in (False, True):
        f = os.path.join(PREDS, f"TEST_crf{'_pf' if pf else ''}.json")
        if os.path.exists(f):
            st = json.load(open(f)); preds = {h: {"states": s} for h, s in st.items()}
            L += ["", f"### Feature CRF (letter states only), {'with' if pf else 'without'} Expert Rules post-filter", "",
                  report.table([(s, lib.evaluate(sets[s], preds)) for s in TSETS], ["state_acc", "state_macro_f1", "f1_silent", "f1_sakin", "f1_moving"])]
    wazn = {s: sum(r["gold_verdict"]["wazn"] == "salim" for r in sets[s] if r["gold_verdict"]) / max(1, sum(1 for r in sets[s] if r["gold_verdict"])) for s in TSETS}
    L += ["", "### Reference: accuracy of always answering سليم (wazn)", "", "| set | accuracy |", "|---|---|"] + [f"| {s} | {wazn[s]:.3f} |" for s in TSETS]
    print(report.write("archive/test_trial_2026-11-05.md", "\n".join(L)))


if __name__ == "__main__":
    {"crf": run_crf, "lexicon": run_lexicon, "byt5": run_byt5, "report": build_report}[sys.argv[1]]()
