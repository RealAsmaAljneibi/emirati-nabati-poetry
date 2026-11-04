# CRF baseline: letter states (T3)

Model: `sklearn_crfsuite` linear-chain CRF over the letters of the printed hemistich. Evaluated on **val** only (test untouched). Macro-F1 is over silent, sakin and moving; `doubled` occurs once in val and is shown separately. Labels are the engine's letter states aligned to the printed letters (`letters.jsonl`); `silent` also covers any printed letter the alignment could not map to the reading, so these labels are silver, not hand-annotated. 95 % CIs: poem-level bootstrap, 1000 resamples.

## OOV (words not in train)

| set | lines | OOV tokens | lines with an OOV word |
|---|---|---|---|
| full | 316 | 0.613 | 0.994 |
| poet_disjoint | 102 | 0.609 | 1.000 |
| clean | 135 | 0.592 | 0.985 |

## Learning curve, spec features (val, unconstrained; mean of 3 seeds, full-val numbers)

| train lines | state acc | macro-F1 | F1 silent | F1 sakin | F1 moving |
|---|---|---|---|---|---|
| 100 | 0.886 | 0.851 | 0.979 | 0.754 | 0.821 |
| 200 | 0.894 | 0.861 | 0.982 | 0.770 | 0.830 |
| 300 | 0.901 | 0.870 | 0.983 | 0.786 | 0.841 |
| 316 | 0.902 | 0.871 | 0.984 | 0.788 | 0.842 |

## Learning curve, spec features + whole word (val, unconstrained; mean of 3 seeds, full-val numbers)

| train lines | state acc | macro-F1 | F1 silent | F1 sakin | F1 moving |
|---|---|---|---|---|---|
| 100 | 0.888 | 0.854 | 0.980 | 0.757 | 0.824 |
| 200 | 0.896 | 0.864 | 0.982 | 0.775 | 0.835 |
| 300 | 0.901 | 0.869 | 0.983 | 0.784 | 0.841 |
| 316 | 0.901 | 0.869 | 0.984 | 0.783 | 0.840 |

## Chosen on val: whole-word feature = False, c1 = 0.3, c2 = 0.1 (macro-F1 0.877)

### Without the Expert Rules post-filter (R1 / R2 / F1 constrained decoding)

| set | n lines | state acc | state macro-F1 | F1 silent | F1 sakin | F1 moving | F1 doubled |
|---|---|---|---|---|---|---|---|
| full | 316 | 0.906 [0.854, 0.934] | 0.877 [0.860, 0.888] | 0.984 [0.940, 0.992] | 0.796 [0.773, 0.820] | 0.850 [0.832, 0.867] | 0.000 [0.000, 0.000] |
| poet_disjoint | 102 | 0.858 [0.828, 0.889] | 0.868 [0.840, 0.889] | 0.914 [0.888, 0.928] | 0.826 [0.779, 0.871] | 0.864 [0.819, 0.904] | 0.000 [0.000, 0.000] |
| clean | 135 | 0.902 [0.848, 0.937] | 0.880 [0.854, 0.899] | 0.984 [0.941, 0.993] | 0.806 [0.767, 0.837] | 0.850 [0.817, 0.879] | 0.000 [0.000, 0.000] |

Val lines whose predicted state sequence has an R1/R2/F1 flag: 139 of 316.

### With the Expert Rules post-filter (R1 / R2 / F1 constrained decoding)

| set | n lines | state acc | state macro-F1 | F1 silent | F1 sakin | F1 moving | F1 doubled |
|---|---|---|---|---|---|---|---|
| full | 316 | 0.910 [0.856, 0.937] | 0.883 [0.863, 0.893] | 0.983 [0.934, 0.991] | 0.808 [0.786, 0.828] | 0.857 [0.838, 0.873] | 0.000 [0.000, 0.000] |
| poet_disjoint | 102 | 0.859 [0.830, 0.882] | 0.869 [0.843, 0.884] | 0.913 [0.861, 0.936] | 0.831 [0.789, 0.865] | 0.864 [0.822, 0.899] | 0.000 [0.000, 0.000] |
| clean | 135 | 0.905 [0.850, 0.938] | 0.884 [0.859, 0.901] | 0.982 [0.930, 0.992] | 0.816 [0.784, 0.840] | 0.855 [0.825, 0.881] | 0.000 [0.000, 0.000] |

Val lines whose predicted state sequence has an R1/R2/F1 flag: 0 of 316.

## Why the post-filter is approximate here

The Expert Rules apply to the Khalīlī string of the whole reading, which includes sounds the printed text does not have (helping vowels, doubled letters, inserted madd). A state sequence over printed letters only is a partial view: **120 of 316 gold val lines already show an R1/R2/F1 flag in that view**. The constrained decoder therefore forces some gold-correct predictions to change; the with/without rows measure exactly that cost. The same rules are applied exactly (on the full reading) in the reading-model post-filter, where this problem does not arise.

States-only models cannot be pushed through the scanner honestly: realising the *gold* states as a reading reproduces the gold wazn verdict on only 125 of 316 val lines, so no verdict column is reported for the CRF.
