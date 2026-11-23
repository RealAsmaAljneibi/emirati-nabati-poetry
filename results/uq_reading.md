# Uncertainty quantification for the reading model

Out-of-fold predictions on the development pool (632 lines, 5 folds), seeds [1, 2, 3]. **u** is a score per line, higher = more likely wrong. Primary correctness event: the verdict of the predicted reading equals the gold verdict. Secondary: the predicted reading sounds like the gold to the meter (metrical edit distance 0). PRR: 1 = as good as the oracle, 0 = random, below 0 = worse than random. The poet-disjoint column rests on only 22 lines, so its PRR values are noise (the random score ranges from -0.7 to +0.1 there); read the full and clean columns. Risk–coverage AUC: lower is better; an uninformative score gets the overall error rate. Intervals are bootstrap over poems, **sampling noise only**. The scores are computed by `pipeline/eval/uq.py` with the definitions of LM-Polygraph's `ue_metrics` (the package is installed without its dependencies and cross-checked in `results/uq_polygraph_check.md`).

## Ranking of u, primary event: verdict correct

| u | PRR full (seeds) | PRR poet-disjoint | PRR clean | risk–coverage AUC (full) | AUROC error detection (full) |
|---|---|---|---|---|---|
| engine_flags | 0.35 [0.34–0.36] | 0.11 [0.04–0.14] | 0.33 [0.32–0.34] | 0.403 [0.370–0.421] | 0.63 [0.63–0.64] |
| byt5_nll | 0.28 [0.22–0.31] | 0.50 [0.23–0.72] | 0.22 [0.17–0.32] | 0.393 [0.366–0.427] | 0.64 [0.62–0.66] |
| cocoa | 0.26 [0.22–0.30] | 0.37 [0.30–0.41] | 0.19 [0.15–0.27] | 0.404 [0.382–0.439] | 0.63 [0.60–0.65] |
| sample_disagree | 0.20 [0.17–0.25] | 0.35 [0.33–0.36] | 0.13 [0.08–0.19] | 0.427 [0.410–0.459] | 0.60 [0.58–0.63] |
| lexicon_oov | 0.12 [0.08–0.15] | 0.52 [0.17–0.87] | 0.06 [0.01–0.12] | 0.456 [0.451–0.464] | 0.56 [0.54–0.58] |
| vote_disagree | 0.08 [0.05–0.12] | 0.14 [-0.12–0.36] | 0.09 [0.07–0.10] | 0.440 [0.418–0.470] | 0.56 [0.54–0.58] |
| crf_min_marginal | 0.05 [0.03–0.07] | -0.58 [-0.76–-0.41] | 0.15 [0.13–0.18] | 0.452 [0.437–0.465] | 0.55 [0.55–0.55] |
| crf_entropy | 0.04 [0.02–0.05] | -0.31 [-0.45–-0.07] | 0.12 [0.10–0.14] | 0.558 [0.549–0.566] | 0.48 [0.47–0.49] |
| lexicon_vs_byt5 | 0.04 [-0.00–0.07] | -0.18 [-0.41–0.05] | 0.01 [-0.02–0.04] | 0.483 [0.479–0.490] | 0.52 [0.50–0.54] |
| random | 0.03 [0.00–0.05] | -0.16 [-0.74–0.18] | 0.08 [0.04–0.14] | 0.499 [0.477–0.520] | 0.51 [0.50–0.52] |
| length | -0.01 [-0.03–0.02] | 0.01 [-0.13–0.12] | 0.03 [-0.00–0.09] | 0.526 [0.504–0.537] | 0.48 [0.47–0.49] |

Overall error rate for this event (seed 1): 0.522, i.e. the risk–coverage AUC of an uninformative score. Lines: 632.

## Ranking of u, secondary event: reading sounds right to the meter

| u | PRR full (seeds) | PRR poet-disjoint | PRR clean | risk–coverage AUC (full) | AUROC error detection (full) |
|---|---|---|---|---|---|
| byt5_nll | 0.38 [0.32–0.43] | 0.58 [0.16–0.88] | 0.31 [0.23–0.37] | 0.522 [0.484–0.552] | 0.67 [0.64–0.69] |
| cocoa | 0.37 [0.33–0.42] | 0.62 [0.23–0.88] | 0.29 [0.24–0.31] | 0.528 [0.493–0.555] | 0.66 [0.63–0.68] |
| engine_flags | 0.35 [0.34–0.36] | 0.08 [0.02–0.12] | 0.34 [0.33–0.35] | 0.571 [0.538–0.588] | 0.60 [0.60–0.61] |
| sample_disagree | 0.29 [0.28–0.30] | 0.57 [0.31–0.71] | 0.20 [0.17–0.22] | 0.551 [0.521–0.571] | 0.62 [0.61–0.64] |
| length | 0.12 [0.11–0.13] | -0.22 [-0.32–-0.12] | 0.17 [0.14–0.19] | 0.647 [0.624–0.663] | 0.52 [0.52–0.53] |
| vote_disagree | 0.12 [0.07–0.19] | 0.10 [-0.02–0.27] | 0.12 [0.08–0.16] | 0.574 [0.551–0.598] | 0.57 [0.55–0.59] |
| lexicon_oov | 0.10 [0.05–0.14] | 0.68 [0.54–0.87] | 0.07 [-0.04–0.23] | 0.615 [0.612–0.620] | 0.55 [0.53–0.56] |
| crf_min_marginal | 0.08 [0.06–0.11] | -0.52 [-0.70–-0.38] | 0.26 [0.24–0.27] | 0.599 [0.573–0.612] | 0.55 [0.55–0.56] |
| random | 0.07 [0.06–0.08] | -0.07 [-0.44–0.24] | 0.09 [0.07–0.13] | 0.633 [0.624–0.649] | 0.52 [0.52–0.53] |
| crf_entropy | 0.06 [0.06–0.07] | 0.03 [-0.22–0.29] | 0.15 [0.12–0.17] | 0.681 [0.670–0.691] | 0.50 [0.49–0.50] |
| lexicon_vs_byt5 | 0.03 [0.02–0.03] | -0.20 [-0.41–-0.03] | 0.06 [0.03–0.08] | 0.623 [0.614–0.628] | 0.52 [0.52–0.53] |

Overall error rate for this event (seed 1): 0.661, i.e. the risk–coverage AUC of an uninformative score. Lines: 632.

## Calibration and abstention for the best source on the primary event (`cocoa`, seed 1)

Cross-fitted isotonic map (fitted on 4 folds, applied to the 5th). Brier score 0.245 (the constant base-rate forecast scores 0.250); ECE 0.052 (5 bins; with 632 lines the bins are noisy).

| P(correct) bin | lines | mean predicted | observed correct |
|---|---|---|---|
| 0.0–0.2 | 8 | 0.08 | 0.12 |
| 0.2–0.4 | 189 | 0.34 | 0.35 |
| 0.4–0.6 | 335 | 0.52 | 0.55 |
| 0.6–0.8 | 92 | 0.64 | 0.46 |
| 0.8–1.0 | 8 | 1.00 | 0.88 |

**Abstention** (threshold chosen on the other folds for 0.9 selective accuracy, applied on the held-out fold): kept 28 of 632 lines (coverage 0.04), accuracy of the kept lines 0.643 against 0.478 for all lines; the remaining 604 lines are the interface's "review" tier. Abstaining never edits a reading and never changes an engine verdict.

## How much a better selector could gain

- Verdict right for the top beam: 0.478.
- Verdict right for at least one of the 4 beams: 0.630.
- Verdict right for at least one of the 5 samples: 0.639. The gap to the top beam is the headroom for a selector (for example engine-ranked decoding, which needs Asma's ruling).

## One line followed through every score (running example)

Line `ZAY-0042_3_A` (seed 1); the verdict of the predicted reading is wrong. The text is not reproduced here.

| u | raw value |
|---|---|
| byt5_nll | 0.046 |
| sample_disagree | 0.105 |
| cocoa | 0.005 |
| vote_disagree | 0.600 |
| engine_flags | 1.000 |
| length | 24.000 |
| random | 0.859 |
| crf_min_marginal | 0.421 |
| crf_entropy | 0.298 |
| lexicon_oov | 0.500 |
| lexicon_vs_byt5 | 0.500 |

Calibrated P(correct) from `cocoa`: 0.49; abstained: yes.
