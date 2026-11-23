# Uncertainty quantification for the reading model (qwen3-1.7b + LoRA)

Out-of-fold predictions on the development pool (632 lines, 5 folds), seeds [1, 2, 3]. **u** is a score per line, higher = more likely wrong. Primary correctness event: the verdict of the predicted reading equals the gold verdict. Secondary: the predicted reading sounds like the gold to the meter (metrical edit distance 0). PRR: 1 = as good as the oracle, 0 = random, below 0 = worse than random. The poet-disjoint column rests on only 22 lines, so its PRR values are noise (the random score ranges from -0.7 to +0.1 there); read the full and clean columns. Risk–coverage AUC: lower is better; an uninformative score gets the overall error rate. Intervals are bootstrap over poems, **sampling noise only**. The scores are computed by `pipeline/eval/uq.py` with the definitions of LM-Polygraph's `ue_metrics` (the package is installed without its dependencies and cross-checked in `results/uq_polygraph_check.md`).

## Ranking of u, primary event: verdict correct

| u | PRR full (seeds) | PRR poet-disjoint | PRR clean | risk–coverage AUC (full) | AUROC error detection (full) |
|---|---|---|---|---|---|
| engine_flags | 0.35 [0.34–0.36] | 0.24 [0.14–0.36] | 0.33 [0.31–0.35] | 0.567 [0.556–0.575] | 0.61 [0.60–0.61] |
| cocoa | 0.29 [0.19–0.35] | -0.03 [-0.58–0.26] | 0.33 [0.17–0.45] | 0.527 [0.508–0.540] | 0.63 [0.59–0.66] |
| byt5_nll | 0.28 [0.21–0.31] | 0.02 [-0.51–0.30] | 0.32 [0.20–0.38] | 0.532 [0.507–0.544] | 0.62 [0.58–0.65] |
| sample_disagree | 0.27 [0.18–0.34] | 0.06 [-0.35–0.31] | 0.31 [0.19–0.40] | 0.531 [0.520–0.542] | 0.62 [0.59–0.65] |
| vote_disagree | 0.17 [0.11–0.21] | -0.06 [-0.09–-0.00] | 0.24 [0.19–0.28] | 0.544 [0.524–0.564] | 0.59 [0.57–0.60] |
| lexicon_oov | 0.16 [0.11–0.20] | -0.13 [-0.27–0.08] | 0.09 [-0.03–0.16] | 0.588 [0.581–0.593] | 0.57 [0.54–0.58] |
| lexicon_vs_byt5 | 0.16 [0.11–0.19] | -0.54 [-1.54–0.31] | 0.18 [0.13–0.25] | 0.581 [0.572–0.592] | 0.57 [0.55–0.58] |
| crf_min_marginal | 0.14 [0.10–0.19] | 0.16 [-0.44–0.50] | 0.21 [0.15–0.28] | 0.563 [0.542–0.574] | 0.58 [0.56–0.59] |
| crf_entropy | 0.08 [0.04–0.10] | 0.27 [-0.35–0.86] | 0.19 [0.19–0.20] | 0.660 [0.645–0.676] | 0.50 [0.48–0.51] |
| length | 0.08 [0.04–0.10] | 0.37 [-0.28–0.77] | 0.20 [0.13–0.24] | 0.613 [0.606–0.622] | 0.53 [0.52–0.54] |
| random | -0.01 [-0.06–0.07] | 0.11 [0.04–0.21] | 0.04 [-0.10–0.12] | 0.629 [0.608–0.661] | 0.50 [0.47–0.52] |

Overall error rate for this event (seed 1): 0.646, i.e. the risk–coverage AUC of an uninformative score. Lines: 632.

## Ranking of u, secondary event: reading sounds right to the meter

| u | PRR full (seeds) | PRR poet-disjoint | PRR clean | risk–coverage AUC (full) | AUROC error detection (full) |
|---|---|---|---|---|---|
| cocoa | 0.46 [0.32–0.58] | -0.13 [-1.63–1.00] | 0.52 [0.34–0.62] | 0.669 [0.651–0.682] | 0.66 [0.62–0.71] |
| sample_disagree | 0.44 [0.31–0.58] | 0.00 [-1.24–1.00] | 0.51 [0.36–0.59] | 0.673 [0.661–0.683] | 0.66 [0.62–0.70] |
| byt5_nll | 0.43 [0.33–0.52] | -0.03 [-1.52–1.00] | 0.47 [0.34–0.54] | 0.673 [0.649–0.687] | 0.65 [0.61–0.69] |
| engine_flags | 0.33 [0.31–0.35] | -0.18 [-1.09–0.35] | 0.31 [0.29–0.35] | 0.743 [0.739–0.748] | 0.58 [0.58–0.59] |
| lexicon_vs_byt5 | 0.29 [0.28–0.31] | -0.24 [-1.62–0.79] | 0.31 [0.25–0.36] | 0.709 [0.708–0.711] | 0.61 [0.60–0.61] |
| vote_disagree | 0.23 [0.14–0.29] | -0.29 [-0.67–-0.08] | 0.34 [0.28–0.43] | 0.696 [0.677–0.708] | 0.60 [0.58–0.62] |
| crf_min_marginal | 0.23 [0.20–0.28] | -0.84 [-1.36–-0.37] | 0.38 [0.32–0.46] | 0.712 [0.705–0.722] | 0.59 [0.58–0.60] |
| lexicon_oov | 0.20 [0.18–0.22] | 0.60 [-0.20–1.00] | 0.17 [0.09–0.27] | 0.735 [0.733–0.737] | 0.57 [0.56–0.58] |
| length | 0.18 [0.15–0.20] | 0.11 [-1.47–1.00] | 0.36 [0.27–0.44] | 0.757 [0.754–0.760] | 0.55 [0.54–0.55] |
| crf_entropy | 0.12 [0.09–0.14] | -0.43 [-1.36–0.10] | 0.26 [0.20–0.37] | 0.784 [0.772–0.791] | 0.51 [0.51–0.52] |
| random | -0.01 [-0.07–0.09] | 0.03 [-0.49–0.60] | -0.01 [-0.20–0.20] | 0.764 [0.745–0.784] | 0.50 [0.48–0.53] |

Overall error rate for this event (seed 1): 0.780, i.e. the risk–coverage AUC of an uninformative score. Lines: 632.

## Calibration and abstention for the best source on the primary event (`cocoa`, seed 1)

Cross-fitted isotonic map (fitted on 4 folds, applied to the 5th). Brier score 0.227 (the constant base-rate forecast scores 0.229); ECE 0.076 (5 bins; with 632 lines the bins are noisy).

| P(correct) bin | lines | mean predicted | observed correct |
|---|---|---|---|
| 0.0–0.2 | 79 | 0.16 | 0.23 |
| 0.2–0.4 | 319 | 0.32 | 0.36 |
| 0.4–0.6 | 187 | 0.44 | 0.32 |
| 0.6–0.8 | 36 | 0.77 | 0.67 |
| 0.8–1.0 | 11 | 1.00 | 0.64 |

**Abstention** (threshold chosen on the other folds for 0.9 selective accuracy, applied on the held-out fold): kept 11 of 632 lines (coverage 0.02), accuracy of the kept lines 0.636 against 0.354 for all lines; the remaining 621 lines are the interface's "review" tier. Abstaining never edits a reading and never changes an engine verdict.

## How much a better selector could gain

- Verdict right for the top beam: 0.354.
- Verdict right for at least one of the 4 beams: 0.487.
- Verdict right for at least one of the 5 samples: 0.536. The gap to the top beam is the headroom for a selector (for example engine-ranked decoding, which needs Asma's ruling).

## One line followed through every score (running example)

Line `ZAY-0045_5_A` (seed 1); the verdict of the predicted reading is wrong. The text is not reproduced here.

| u | raw value |
|---|---|
| byt5_nll | 0.119 |
| sample_disagree | 0.221 |
| cocoa | 0.026 |
| vote_disagree | 0.800 |
| engine_flags | 0.000 |
| length | 37.000 |
| random | 0.249 |
| crf_min_marginal | 0.506 |
| crf_entropy | 0.391 |
| lexicon_oov | 1.000 |
| lexicon_vs_byt5 | 0.486 |

Calibrated P(correct) from `cocoa`: 0.38; abstained: yes.
