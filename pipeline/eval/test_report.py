#!/usr/bin/env python3
"""
test_report.py - the single test table (EVALUATION_PROTOCOL §3.3; experiment log M9). Reads the three test runs written by
`fold_runs.py --test` (ByT5 + LoRA r16 on all 632 development lines, 12 fixed epochs, seeds 1-3) and scores them with the same per-line
metrics as the folds (fold_eval.perline, metrics_report.table), on full / poet-disjoint / clean test. Baselines on the same lines: a lexicon
built from the development lines, the print as is, and the gold reading through the engine. Beside it the out-of-fold development value, so the
step from development to test is visible. Nothing is fitted on test. No verse is written.
Output: results/test_byt5.md
Usage: python pipeline/eval/test_report.py
"""
import json, os, statistics, sys
sys.path.insert(0, os.path.dirname(__file__))
import lib, fold_eval as FE
import metrics_report as MR
import reading_models as RM
from common import ROOT

OUT = os.path.join(ROOT, "results/test_byt5.md")


def test_runs():
    paths = [os.path.join(FE.DIR, f"byt5_r16_nall_ftest_s{s}.json") for s in (1, 2, 3)]
    return [json.load(open(p, encoding="utf-8")) for p in paths if os.path.exists(p)]


def main():
    corpus = lib.load_corpus(); lib.attach_gold_verdicts(corpus)
    runs = test_runs()
    if not runs:
        raise SystemExit("no test run: python pipeline/eval/fold_runs.py --test")
    sets = lib.subsets(corpus, "test")
    hids = {r["hid"] for r in sets["full"]}
    per = [FE.perline(corpus, {h: c[0] for h, c in r["cands"].items() if h in hids}) for r in runs]
    dev = [r for r in corpus.values() if r["split"] in ("train", "val")]
    lex = RM.build_lexicon(dev)
    rows = [(f"ByT5 + LoRA r16, all development lines, {len(runs)} seeds", "learned", per, {}),
            ("lexicon lookup (built from the development lines)", "baseline", [FE.perline(corpus, {h: c[0] for h, c in RM.lexicon_predict(lex, sets["full"]).items()})], {}),
            ("print as is (no change)", "baseline", [FE.perline(corpus, {h: corpus[h]["original"] for h in hids})], {}),
            ("gold reading through the engine (what a perfect model scores)", "baseline", [FE.perline(corpus, {h: corpus[h]["reading"] for h in hids})], {})]
    meta = [{k: r.get(k) for k in ("seed", "n_train", "fixed_epochs", "seconds", "seconds_per_hemistich_beam4")} for r in runs]
    L = ["# Test evaluation of the reading model (one run, three seeds)", "",
         "Written by `pipeline/eval/test_report.py` from the runs of `pipeline/eval/fold_runs.py --test` (EVALUATION_PROTOCOL §3.3, experiment log M9). "
         f"The model is ByT5 (Fine-Tashkeel) + LoRA r16, trained on all {meta[0]['n_train']} development lines (train and validation poems) for "
         f"{meta[0]['fixed_epochs']} fixed epochs, the median best epoch of the 15 out-of-fold runs; seeds {', '.join(str(m['seed']) for m in meta)}. "
         "The test poems were decoded once per seed and nothing was tuned on them. Metrics, their order and the pronunciation score are those of "
         "`results/metrics_guide.md`; each column says whether higher or lower is better. Seed mean with min–max in brackets; intervals are a bootstrap "
         "over poems, **sampling noise only**. No line of verse appears here.", ""]
    for name in ("full", "poet_disjoint", "clean"):
        sub = {r["hid"] for r in sets[name]}
        title = {"full": "All test poems", "poet_disjoint": "Poems whose poet has no development poem (poet-disjoint)",
                 "clean": "Lines whose last change involved no template (clean)"}[name]
        L += [f"## {title}: {len(sub)} lines, {len({corpus[h]['poem_id'] for h in sub})} poems", ""]
        L += MR.table(rows, sub) + [""]
    FE.MODEL[0] = "byt5"
    ss = [s for s in (1, 2, 3) if FE.complete("all", s)]
    if ss:
        oof = [FE.load_runs("all", s) for s in ss]
        dper = [FE.perline(corpus, {h: c[0] for h, c in r["cands"].items()}) for r in oof]
        L += ["## Development reference: the same model, out-of-fold on the 632 development lines", "",
              "Each development line predicted by a model that did not see its poem (5 folds × 3 seeds, early stopping).", ""]
        L += MR.table([("ByT5 + LoRA r16, out-of-fold", "learned", dper, {})], {h for h in dper[0]}) + [""]
    secs = [m["seconds_per_hemistich_beam4"] for m in meta if m.get("seconds_per_hemistich_beam4")]
    L += ["## Run facts", "",
          "| seed | training lines | epochs | training seconds | seconds per hemistich (beam 4) |", "|---|---|---|---|---|"]
    L += [f"| {m['seed']} | {m['n_train']} | {m['fixed_epochs']} | {m['seconds']} | {m['seconds_per_hemistich_beam4']} |" for m in meta]
    if secs:
        L += ["", f"Mean decoding time {statistics.mean(secs):.3f} s per hemistich on the laptop (lower is better)."]
    open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
