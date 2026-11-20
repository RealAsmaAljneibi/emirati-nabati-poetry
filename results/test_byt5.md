# Test evaluation of the reading model (one run, three seeds)

Written by `pipeline/eval/test_report.py` from the runs of `pipeline/eval/fold_runs.py --test` (EVALUATION_PROTOCOL §3.3, experiment log M9). The model is ByT5 (Fine-Tashkeel) + LoRA r16, trained on all 632 development lines (train and validation poems) for 12 fixed epochs, the median best epoch of the 15 out-of-fold runs; seeds 1, 2, 3. The test poems were decoded once per seed and nothing was tuned on them. Metrics, their order and the pronunciation score are those of `results/metrics_guide.md`; each column says whether higher or lower is better. Seed mean with min–max in brackets; intervals are a bootstrap over poems, **sampling noise only**. No line of verse appears here.

## All test poems: 696 lines, 29 poems

| row | n | pronunciation score (higher is better) | mark error (lower) | sukun recall (higher) | tolerant letter error (lower) [interval] | long beat recall (higher) | short beat recall (higher) | tolerant metrical distance (lower) [interval] | beat distance (lower) | rhyme sound (higher) [interval] | metrical edit distance (lower) | MCC (higher) | verdict accuracy (higher) [interval] | sound share (higher) | rhyme verdict accuracy (higher) | rhyme letters (higher) | class metrical distance (lower) | CER as scored (lower) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ByT5 + LoRA r16, all development lines, 3 seeds | 694 | 0.842 [0.840–0.844] | 0.062 [0.062–0.063] | 0.904 [0.902–0.909] | 0.020 [0.019–0.020]  [0.016, 0.024] | 0.922 [0.917–0.930] | 0.815 [0.794–0.830] | 0.069 [0.067–0.070]  [0.063, 0.076] | 0.124 [0.120–0.128] | 0.739 [0.738–0.742]  [0.623, 0.845] | 0.073 [0.071–0.074] | 0.21 [0.19–0.22] | 0.460 [0.447–0.477]  [0.407, 0.510] | 0.420 [0.408–0.441] | 0.945 [0.944–0.947] | 0.829 [0.827–0.833] | 0.078 [0.076–0.079] | 0.126 [0.123–0.131] |
| lexicon lookup (built from the development lines) | 694 | 0.411 | 0.534 | 0.244 | 0.049  [0.044, 0.054] | 0.320 | 0.155 | 0.675  [0.660, 0.688] | 0.721 | 0.049  [0.024, 0.081] | 0.679 | 0.03 | 0.059  [0.032, 0.091] | 0.009 | 0.307 | 0.055 | 0.657 | 0.420 |
| print as is (no change) | 694 | 0.280 | 0.702 | 0.014 | 0.033  [0.028, 0.039] | 0.022 | 0.017 | 0.943  [0.934, 0.951] | 0.962 | 0.000  [0.000, 0.000] | 0.944 | 0.00 | 0.049  [0.021, 0.085] | 0.000 | 0.219 | 0.000 | 0.899 | 0.504 |
| gold reading through the engine (what a perfect model scores) | 694 | 1.000 | 0.000 | 1.000 | 0.000  [0.000, 0.000] | 1.000 | 1.000 | 0.000  [0.000, 0.000] | 0.000 | 1.000  [1.000, 1.000] | 0.000 | 1.00 | 1.000  [1.000, 1.000] | 0.927 | 1.000 | 1.000 | 0.017 | 0.000 |

## Poems whose poet has no development poem (poet-disjoint): 224 lines, 9 poems

| row | n | pronunciation score (higher is better) | mark error (lower) | sukun recall (higher) | tolerant letter error (lower) [interval] | long beat recall (higher) | short beat recall (higher) | tolerant metrical distance (lower) [interval] | beat distance (lower) | rhyme sound (higher) [interval] | metrical edit distance (lower) | MCC (higher) | verdict accuracy (higher) [interval] | sound share (higher) | rhyme verdict accuracy (higher) | rhyme letters (higher) | class metrical distance (lower) | CER as scored (lower) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ByT5 + LoRA r16, all development lines, 3 seeds | 224 | 0.825 [0.824–0.829] | 0.064 [0.063–0.065] | 0.902 [0.899–0.904] | 0.014 [0.013–0.016]  [0.008, 0.022] | 0.915 [0.909–0.920] | 0.801 [0.781–0.817] | 0.073 [0.071–0.075]  [0.058, 0.084] | 0.130 [0.126–0.136] | 0.637 [0.625–0.647]  [0.445, 0.856] | 0.075 [0.072–0.077] | 0.16 [0.15–0.17] | 0.420 [0.393–0.451]  [0.336, 0.525] | 0.394 [0.366–0.429] | 0.923 [0.920–0.929] | 0.744 [0.741–0.746] | 0.080 [0.078–0.082] | 0.125 [0.123–0.128] |
| lexicon lookup (built from the development lines) | 224 | 0.412 | 0.531 | 0.247 | 0.044  [0.035, 0.054] | 0.316 | 0.170 | 0.676  [0.640, 0.708] | 0.723 | 0.045  [0.004, 0.144] | 0.679 | 0.02 | 0.040  [0.012, 0.076] | 0.009 | 0.348 | 0.045 | 0.650 | 0.417 |
| print as is (no change) | 224 | 0.284 | 0.697 | 0.019 | 0.024  [0.019, 0.028] | 0.019 | 0.036 | 0.945  [0.920, 0.965] | 0.969 | 0.000  [0.000, 0.000] | 0.946 | 0.00 | 0.027  [0.004, 0.062] | 0.000 | 0.219 | 0.000 | 0.891 | 0.498 |
| gold reading through the engine (what a perfect model scores) | 224 | 1.000 | 0.000 | 1.000 | 0.000  [0.000, 0.000] | 1.000 | 1.000 | 0.000  [0.000, 0.000] | 0.000 | 1.000  [1.000, 1.000] | 0.000 | 1.00 | 1.000  [1.000, 1.000] | 0.964 | 1.000 | 1.000 | 0.011 | 0.000 |

## Lines whose last change involved no template (clean): 284 lines, 29 poems

| row | n | pronunciation score (higher is better) | mark error (lower) | sukun recall (higher) | tolerant letter error (lower) [interval] | long beat recall (higher) | short beat recall (higher) | tolerant metrical distance (lower) [interval] | beat distance (lower) | rhyme sound (higher) [interval] | metrical edit distance (lower) | MCC (higher) | verdict accuracy (higher) [interval] | sound share (higher) | rhyme verdict accuracy (higher) | rhyme letters (higher) | class metrical distance (lower) | CER as scored (lower) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ByT5 + LoRA r16, all development lines, 3 seeds | 283 | 0.857 [0.855–0.859] | 0.052 [0.051–0.053] | 0.920 [0.917–0.922] | 0.015 [0.014–0.016]  [0.009, 0.021] | 0.929 [0.925–0.935] | 0.830 [0.808–0.847] | 0.061 [0.059–0.062]  [0.053, 0.070] | 0.112 [0.109–0.116] | 0.756 [0.749–0.763]  [0.616, 0.874] | 0.064 [0.063–0.065] | 0.27 [0.23–0.29] | 0.506 [0.491–0.516]  [0.417, 0.577] | 0.438 [0.431–0.449] | 0.946 [0.943–0.947] | 0.840 [0.837–0.845] | 0.073 [0.072–0.074] | 0.114 [0.114–0.115] |
| lexicon lookup (built from the development lines) | 283 | 0.412 | 0.535 | 0.245 | 0.044  [0.036, 0.052] | 0.309 | 0.156 | 0.683  [0.663, 0.704] | 0.727 | 0.060  [0.029, 0.103] | 0.687 | 0.03 | 0.092  [0.043, 0.155] | 0.007 | 0.346 | 0.067 | 0.663 | 0.418 |
| print as is (no change) | 283 | 0.280 | 0.702 | 0.011 | 0.028  [0.023, 0.034] | 0.022 | 0.019 | 0.945  [0.933, 0.956] | 0.960 | 0.000  [0.000, 0.000] | 0.945 | 0.00 | 0.081  [0.023, 0.152] | 0.000 | 0.208 | 0.000 | 0.896 | 0.501 |
| gold reading through the engine (what a perfect model scores) | 283 | 1.000 | 0.000 | 1.000 | 0.000  [0.000, 0.000] | 1.000 | 1.000 | 0.000  [0.000, 0.000] | 0.000 | 1.000  [1.000, 1.000] | 0.000 | 1.00 | 1.000  [1.000, 1.000] | 0.883 | 1.000 | 1.000 | 0.020 | 0.000 |

## Development reference: the same model, out-of-fold on the 632 development lines

Each development line predicted by a model that did not see its poem (5 folds × 3 seeds, early stopping).

| row | n | pronunciation score (higher is better) | mark error (lower) | sukun recall (higher) | tolerant letter error (lower) [interval] | long beat recall (higher) | short beat recall (higher) | tolerant metrical distance (lower) [interval] | beat distance (lower) | rhyme sound (higher) [interval] | metrical edit distance (lower) | MCC (higher) | verdict accuracy (higher) [interval] | sound share (higher) | rhyme verdict accuracy (higher) | rhyme letters (higher) | class metrical distance (lower) | CER as scored (lower) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ByT5 + LoRA r16, out-of-fold | 632 | 0.839 [0.836–0.842] | 0.062 [0.060–0.065] | 0.906 [0.904–0.908] | 0.022 [0.021–0.022]  [0.018, 0.026] | 0.928 [0.928–0.930] | 0.809 [0.791–0.825] | 0.067 [0.064–0.070]  [0.058, 0.076] | 0.122 [0.119–0.125] | 0.759 [0.747–0.767]  [0.657, 0.848] | 0.071 [0.069–0.073] | 0.15 [0.14–0.17] | 0.492 [0.478–0.511]  [0.427, 0.545] | 0.458 [0.443–0.476] | 0.960 [0.957–0.962] | 0.842 [0.834–0.853] | 0.076 [0.074–0.080] | 0.124 [0.121–0.126] |

## Run facts

| seed | training lines | epochs | training seconds | seconds per hemistich (beam 4) |
|---|---|---|---|---|
| 1 | 632 | 12 | 381 | 0.0922 |
| 2 | 632 | 12 | 380 | 0.0915 |
| 3 | 632 | 12 | 373 | 0.0908 |

Mean decoding time 0.091 s per hemistich on the laptop (lower is better).
