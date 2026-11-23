#!/usr/bin/env python3
"""
uq.py - uncertainty quantification for the reading model (EVALUATION_PROTOCOL §6), on the out-of-fold predictions of the development folds.
u = a score per line, higher = more likely wrong. Correctness event (primary): the verdict of the predicted reading equals the gold verdict;
(secondary): the predicted reading sounds like the gold to the meter (metrical edit distance 0).
Sources: ByT5 mean token negative log-probability; disagreement of 5 samples (mean pairwise normalised edit distance); CoCoA (nll x disagreement);
exact-vote disagreement; CRF smallest marginal and entropy; lexicon out-of-vocabulary share; lexicon-vs-ByT5 disagreement; engine flags on the predicted
reading; plus two controls: line length and a random score. Ranking: PRR (rejection to 50 %), risk-coverage AUC, AUROC for error detection.
Calibration: decreasing isotonic map from u to P(correct), cross-fitted by fold (fitted on the other 4 folds); Brier, ECE (5 bins), reliability table.
Abstention: threshold chosen on the other folds for 0.9 selective accuracy, applied on the held-out fold; coverage and accuracy pooled. The metrics are
implemented in metrics.py with the definitions of LM-Polygraph's ue_metrics (the package is not installed; see §6.4). Test is never read.
Output: results/uq_reading.md
"""
import collections, itertools, json, os, random, statistics, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import lib, folds as F, metrics, fold_eval as FE, report
from common import ROOT


def pair_disagreement(xs):
    xs = [lib.norm(x) for x in xs]
    d = [metrics.normalised_edit_distance(a, b) for a, b in itertools.combinations(xs, 2)]
    return sum(d) / len(d) if d else 0.0


def scores_for(corpus, run, cl, seed):
    top = {h: c[0] for h, c in run["cands"].items()}
    rec = FE.perline(corpus, top)
    out = {h: {} for h in rec}
    for h in rec:
        nll = -run["beam_scores"][h][0]
        dis = pair_disagreement(run["samples"][h])
        top_n = lib.norm(top[h])
        out[h]["byt5_nll"] = nll
        out[h]["sample_disagree"] = dis
        out[h]["cocoa"] = nll * dis
        out[h]["vote_disagree"] = 1 - sum(lib.norm(s) == top_n for s in run["samples"][h]) / len(run["samples"][h])
        out[h]["engine_flags"] = float(rec[h]["flags"] > 0)
        out[h]["length"] = float(rec[h]["glen"])
        out[h]["random"] = random.Random(f"{seed}-{h}").random()
        if cl:
            out[h]["crf_min_marginal"] = cl["crf"][h]["u_min_marginal"]; out[h]["crf_entropy"] = cl["crf"][h]["u_entropy"]
            out[h]["lexicon_oov"] = cl["lexicon"][h]["oov"]
            out[h]["lexicon_vs_byt5"] = metrics.normalised_edit_distance(lib.norm(cl["lexicon"][h]["reading"]), top_n)
    return rec, out


def oracle_any(corpus, run, key, rec):
    """share of lines for which at least one of the candidates (beams or samples) gets the gold verdict"""
    ok = collections.defaultdict(int)
    k = len(next(iter(run[key].values())))
    for j in range(k):
        vd = lib.verdicts_from_readings(corpus, {h: v[j] for h, v in run[key].items()}, "poem")
        for h in vd:
            ok[h] |= int(vd[h]["wazn"] == corpus[h]["gold_verdict"]["wazn"])
    return sum(ok[h] for h in rec) / len(rec)


def crossfit(u, c, fold_of, hids, target=0.9):
    """-> calibrated p (cross-fitted by fold) and the abstention outcome (kept mask)"""
    p = {}; kept = {}
    for f in range(F.K):
        tr = [h for h in hids if fold_of[h] != f]; te = [h for h in hids if fold_of[h] == f]
        iso = metrics.Isotonic().fit([u[h] for h in tr], [c[h] for h in tr])
        ptr = iso.predict([u[h] for h in tr])
        thr, _, _ = metrics.selective_accuracy(ptr, [c[h] for h in tr], target)
        for h, v in zip(te, iso.predict([u[h] for h in te])):
            p[h] = float(v); kept[h] = thr is not None and v >= thr
    return p, kept


def main():
    corpus = lib.load_corpus(); lib.attach_gold_verdicts(corpus); folds = F.load(corpus)
    seeds = [s for s in (1, 2, 3) if FE.complete("all", s)]
    if not seeds:
        print("no complete run set yet"); return
    cl = json.load(open(os.path.join(FE.DIR, "classic_oof.json"), encoding="utf-8")) if os.path.exists(os.path.join(FE.DIR, "classic_oof.json")) else None
    pdj = FE.poet_disjoint_lines(corpus, folds)
    fold_of = {r["hid"]: folds[r["poem_id"]] for r in corpus.values() if r["split"] != "test"}
    per_seed = {}
    for s in seeds:
        run = FE.load_runs("all", s)
        rec, u = scores_for(corpus, run, cl, s)
        per_seed[s] = (run, rec, u)
    names = list(per_seed[seeds[0]][2][next(iter(per_seed[seeds[0]][2]))].keys())
    L = [f"# Uncertainty quantification for the reading model ({FE.MODEL[0]} + LoRA)", "",
         "Out-of-fold predictions on the development pool (632 lines, 5 folds), seeds " + str(seeds) + ". **u** is a score per line, higher = more likely wrong. Primary correctness event: the verdict of the "
         "predicted reading equals the gold verdict. Secondary: the predicted reading sounds like the gold to the meter (metrical edit distance 0). PRR: 1 = as good as the oracle, 0 = random, below 0 = worse than random. "
         f"The poet-disjoint column rests on only {len(pdj)} lines, so its PRR values are noise (the random score ranges from -0.7 to +0.1 there); read the full and clean columns. "
         "Risk–coverage AUC: lower is better; an uninformative score gets the overall error rate. Intervals are bootstrap over poems, **sampling noise only**. "
         "The scores are computed by `pipeline/eval/uq.py` with the definitions of LM-Polygraph's `ue_metrics` (the package is installed without its dependencies and cross-checked in `results/uq_polygraph_check.md`).", ""]
    for event in ("v_ok", "med0"):
        title = "primary event: verdict correct" if event == "v_ok" else "secondary event: reading sounds right to the meter"
        L += [f"## Ranking of u, {title}", "", "| u | PRR full (seeds) | PRR poet-disjoint | PRR clean | risk–coverage AUC (full) | AUROC error detection (full) |", "|---|---|---|---|---|---|"]
        rows = []
        for nm in names:
            vals = {"full": [], "pdj": [], "clean": []}; aurc, auc = [], []
            for s in seeds:
                run, rec, u = per_seed[s]
                c = {h: (r["v_ok"] if event == "v_ok" else int(r["med"] == 0)) for h, r in rec.items()}
                for key, flt in (("full", lambda h: True), ("pdj", lambda h: h in pdj), ("clean", lambda h: corpus[h]["clean"])):
                    hs = [h for h in rec if flt(h)]
                    vals[key].append(metrics.prr([u[h][nm] for h in hs], [c[h] for h in hs]))
                hs = list(rec)
                aurc.append(metrics.risk_coverage_auc([u[h][nm] for h in hs], [c[h] for h in hs]))
                auc.append(metrics.auroc([1 - c[h] for h in hs], [u[h][nm] for h in hs]))
            f = lambda xs, p=2: f"{np.nanmean(xs):.{p}f} [{np.nanmin(xs):.{p}f}–{np.nanmax(xs):.{p}f}]" if not all(x != x for x in xs) else "n/a"
            rows.append((np.nanmean(vals["full"]) if not all(x != x for x in vals["full"]) else -9, f"| {nm} | {f(vals['full'])} | {f(vals['pdj'])} | {f(vals['clean'])} | {f(aurc, 3)} | {f(auc)} |"))
        L += [r for _, r in sorted(rows, key=lambda x: -x[0])]
        run, rec, u = per_seed[seeds[0]]
        err = 1 - np.mean([r["v_ok"] if event == "v_ok" else int(r["med"] == 0) for r in rec.values()])
        L += ["", f"Overall error rate for this event (seed {seeds[0]}): {err:.3f}, i.e. the risk–coverage AUC of an uninformative score. Lines: {len(rec)}.", ""]
    # best source calibration + abstention
    run, rec, u = per_seed[seeds[0]]
    hids = list(rec)
    c = {h: rec[h]["v_ok"] for h in hids}
    cand = [n for n in names if n not in ("random", "length", "engine_flags")]   # engine_flags is binary: two values cannot be calibrated into more than two levels
    best = max(cand, key=lambda n: metrics.prr([u[h][n] for h in hids], [c[h] for h in hids]) if metrics.prr([u[h][n] for h in hids], [c[h] for h in hids]) == metrics.prr([u[h][n] for h in hids], [c[h] for h in hids]) else -9)
    L += [f"## Calibration and abstention for the best source on the primary event (`{best}`, seed {seeds[0]})", ""]
    p, kept = crossfit({h: u[h][best] for h in hids}, c, fold_of, hids)
    pv = [p[h] for h in hids]; cv = [c[h] for h in hids]
    L += [f"Cross-fitted isotonic map (fitted on 4 folds, applied to the 5th). Brier score {metrics.brier(pv, cv):.3f} (the constant base-rate forecast scores {metrics.brier([np.mean(cv)] * len(cv), cv):.3f}); "
          f"ECE {metrics.ece(pv, cv):.3f} (5 bins; with 632 lines the bins are noisy).", "", "| P(correct) bin | lines | mean predicted | observed correct |", "|---|---|---|---|"]
    for b in metrics.reliability_bins(pv, cv, 5):
        L.append(f"| {b['lo']:.1f}–{b['hi']:.1f} | {b['n']} | {'' if b['conf'] is None else f'{b['conf']:.2f}'} | {'' if b['acc'] is None else f'{b['acc']:.2f}'} |")
    ks = [h for h in hids if kept[h]]
    L += ["", f"**Abstention** (threshold chosen on the other folds for 0.9 selective accuracy, applied on the held-out fold): kept {len(ks)} of {len(hids)} lines "
          f"(coverage {len(ks) / len(hids):.2f}), accuracy of the kept lines {np.mean([c[h] for h in ks]) if ks else float('nan'):.3f} against {np.mean(cv):.3f} for all lines; "
          f"the remaining {len(hids) - len(ks)} lines are the interface's \"review\" tier. Abstaining never edits a reading and never changes an engine verdict.", ""]
    # sampling oracle
    L += ["## How much a better selector could gain", "",
          f"- Verdict right for the top beam: {np.mean(cv):.3f}.",
          f"- Verdict right for at least one of the 4 beams: {oracle_any(corpus, run, 'cands', rec):.3f}.",
          f"- Verdict right for at least one of the 5 samples: {oracle_any(corpus, run, 'samples', rec):.3f}. The gap to the top beam is the headroom for a selector (for example engine-ranked decoding, which needs Asma's ruling).", ""]
    # running example
    wrong = [h for h in hids if not c[h]]
    srt = sorted(wrong, key=lambda h: abs(p[h] - statistics.median(p[x] for x in wrong)))
    ex = srt[0]
    L += ["## One line followed through every score (running example)", "", f"Line `{ex}` (seed {seeds[0]}); the verdict of the predicted reading is wrong. The text is not reproduced here.", "",
          "| u | raw value |", "|---|---|"] + [f"| {n} | {u[ex][n]:.3f} |" for n in names] + ["", f"Calibrated P(correct) from `{best}`: {p[ex]:.2f}; abstained: {'yes' if not kept[ex] else 'no'}.", ""]
    print(report.write("uq_reading.md" if FE.MODEL[0] == "byt5" else f"uq_reading_{FE.MODEL[0]}.md", "\n".join(L)))   # FOLD_MODEL=qwen3-1.7b -> its own file


if __name__ == "__main__":
    main()
