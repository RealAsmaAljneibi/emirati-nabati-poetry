# Cross-check of the uncertainty metrics against LM-Polygraph

LM-Polygraph (`third_party/lm-polygraph`, installed without its dependencies) computes the metrics below on the same scores and the same event (verdict correct), seeds [1, 2, 3], 632 development lines, out-of-fold. Mean over seeds. Ties in u (the binary scores) are broken at random and averaged in our PRR; the library breaks them by sort order, so the two differ there. PRR over rejection shares 0 to 0.5, as in `uq.py`. The library's ROC-AUC and risk–coverage AUC follow its own orientation and normalisation; where they differ from ours by a constant convention, the column says so.

| u | PRR ours | PRR library | risk–coverage AUC ours | risk–coverage AUC library | AUROC ours | AUROC library |
|---|---|---|---|---|---|---|
| byt5_nll | 0.276 | 0.278 | 0.393 | 0.393 | 0.643 | 0.643 |
| sample_disagree | 0.201 | 0.203 | 0.427 | 0.428 | 0.600 | 0.600 |
| cocoa | 0.262 | 0.264 | 0.404 | 0.404 | 0.630 | 0.630 |
| vote_disagree | 0.079 | 0.140 | 0.471 | 0.471 | 0.558 | 0.558 |
| engine_flags | 0.346 | 0.403 | 0.470 | 0.471 | 0.634 | 0.634 |
| length | -0.012 | -0.012 | 0.529 | 0.530 | 0.481 | 0.481 |
| random | 0.034 | 0.036 | 0.499 | 0.500 | 0.511 | 0.511 |
| crf_min_marginal | 0.054 | 0.056 | 0.452 | 0.452 | 0.548 | 0.548 |
| crf_entropy | 0.040 | 0.042 | 0.558 | 0.559 | 0.485 | 0.485 |
| lexicon_oov | 0.121 | 0.108 | 0.468 | 0.469 | 0.564 | 0.564 |
| lexicon_vs_byt5 | 0.038 | 0.040 | 0.484 | 0.485 | 0.524 | 0.524 |

Reading: the PRR columns should match; a gap in AURC or AUROC that is a constant flip (1 - x) or a rescaling is a convention, not a disagreement. The library's own estimators (token entropy, CoCoA and others) need its model wrapper and its generation loop; they were not run, because the scores of `uq.py` are already CoCoA-style from the stored beams and samples.
