"""
uq_polygraph.py - cross-check of pipeline/eval/uq.py against the LM-Polygraph metric code (third_party/lm-polygraph, installed with --no-deps).
Same per-line scores u and same correctness event (verdict correct); out-of-fold, seeds 1-3, full set. Writes results/uq_polygraph_check.md.
Library: PredictionRejectionArea (area under the prediction-rejection curve; PRR = (area_u - area_random) / (area_oracle - area_random)),
RiskCoverageCurveAUC, ROCAUC. Ours: metrics.prr / risk_coverage_auc / auroc. They should agree up to the library's conventions (stated in the table).
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
import lib, folds as F, fold_eval as FE, metrics, uq
from common import ROOT
from lm_polygraph.ue_metrics import PredictionRejectionArea, RiskCoverageCurveAUC, ROCAUC


def lib_prr(u, correct, max_rej=0.5, n_random=200):
    area = PredictionRejectionArea(max_rejection=max_rej)
    t = np.asarray(correct, float)                       # library target: higher = better
    a_u, a_or = area(list(u), list(t)), area(list(1 - t), list(t))
    rng = np.random.default_rng(0)
    a_rand = float(np.mean([area(list(rng.random(len(t))), list(t)) for _ in range(n_random)]))
    return (a_u - a_rand) / (a_or - a_rand)


def main():
    corpus = lib.load_corpus(); lib.attach_gold_verdicts(corpus)
    cl_path = os.path.join(FE.DIR, "classic_oof.json")
    import json
    cl = json.load(open(cl_path, encoding="utf-8")) if os.path.exists(cl_path) else None
    seeds = [s for s in (1, 2, 3) if FE.complete("all", s)]
    acc = {}
    for s in seeds:
        run = FE.load_runs("all", s)
        rec, u = uq.scores_for(corpus, run, cl, s)
        hids = sorted(rec)
        c = np.array([rec[h]["v_ok"] for h in hids], float)
        for name in u[hids[0]]:
            x = np.array([u[h][name] for h in hids], float)
            if not np.isfinite(x).all():
                continue
            row = acc.setdefault(name, {k: [] for k in ("prr_ours", "prr_lib", "aurc_ours", "aurc_lib", "auroc_ours", "auroc_lib")})
            row["prr_ours"].append(metrics.prr(x, c)); row["prr_lib"].append(lib_prr(x, c))
            row["aurc_ours"].append(metrics.risk_coverage_auc(x, c)); row["aurc_lib"].append(RiskCoverageCurveAUC()(list(x), list(c)))
            row["auroc_ours"].append(metrics.auroc(1 - c, x)); row["auroc_lib"].append(ROCAUC()(list(x), list(1 - c)))
    L = ["# Cross-check of the uncertainty metrics against LM-Polygraph", "",
         f"LM-Polygraph (`third_party/lm-polygraph`, installed without its dependencies) computes the metrics below on the same scores and the same event (verdict correct), seeds {seeds}, 632 development lines, out-of-fold. "
         "Mean over seeds. Ties in u (the binary scores) are broken at random and averaged in our PRR; the library breaks them by sort order, so the two differ there. PRR over rejection shares 0 to 0.5, as in `uq.py`. The library's ROC-AUC and risk–coverage AUC follow its own orientation and normalisation; where they differ from ours by a constant convention, the column says so.", "",
         "| u | PRR ours | PRR library | risk–coverage AUC ours | risk–coverage AUC library | AUROC ours | AUROC library |", "|---|---|---|---|---|---|---|"]
    for name, r in acc.items():
        m = {k: float(np.nanmean(v)) for k, v in r.items()}
        L.append(f"| {name} | {m['prr_ours']:.3f} | {m['prr_lib']:.3f} | {m['aurc_ours']:.3f} | {m['aurc_lib']:.3f} | {m['auroc_ours']:.3f} | {m['auroc_lib']:.3f} |")
    L += ["", "Reading: the PRR columns should match; a gap in AURC or AUROC that is a constant flip (1 - x) or a rescaling is a convention, not a disagreement. "
          "The library's own estimators (token entropy, CoCoA and others) need its model wrapper and its generation loop; they were not run, because the scores of `uq.py` are already CoCoA-style from the stored beams and samples."]
    out = os.path.join(ROOT, "results/uq_polygraph_check.md")
    open(out, "w", encoding="utf-8").write("\n".join(L) + "\n"); print(out)


if __name__ == "__main__":
    main()
