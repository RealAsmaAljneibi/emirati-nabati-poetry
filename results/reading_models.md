# Reading models (T4, val only)

Task: printed hemistich -> phonetic reading. Every number is on **val**; test is not used here. 95 % CIs: poem-level bootstrap, 1000 resamples. Verdict columns run the predicted reading through the rule-based scanner against the poem's gold class reference; 'single bayt' scans each bayt alone. Letter-state columns are computed from the predicted reading the way the gold labels were (silver labels).

## OOV (words not in train) reported with every result

| set | lines | OOV tokens | lines with an OOV word |
|---|---|---|---|
| full | 316 | 0.613 | 0.994 |
| poet_disjoint | 102 | 0.609 | 1.000 |
| clean | 135 | 0.592 | 0.985 |

## Model selection on val (full train, 316 lines)

| run | LoRA r | epochs | reading CER (full val) | wazn verdict acc |
|---|---|---|---|---|
| byt5_r16_n316 | 16 | 12 | 0.1392 | 0.427 |
| byt5_r16_n316_e25 | 16 | 25 | 0.1324 | 0.478 |
| byt5_r8_n316 | 8 | 12 | 0.1446 | 0.415 |
| byt5_r8_n316_e25 | 8 | 25 | 0.1344 | 0.446 |

Chosen: `byt5_r16_n316_e25` (lowest val CER). Base: `basharalrfooh/Fine-Tashkeel`, ByT5-base size (the specified checkpoint was used; no fallback needed).

### lexicon lookup (train words, OOV copied), without Expert Rules post-filter, verdict scope whole poem

| set | n lines | reading exact | reading CER | state acc | state macro-F1 | wazn verdict acc | qāfiya verdict acc | broken P | broken R | broken F1 |
|---|---|---|---|---|---|---|---|---|---|---|
| full | 316 | 0.000 [0.000, 0.000] | 0.441 [0.430, 0.454] | 0.622 [0.415, 0.736] | 0.490 [0.400, 0.521] | 0.051 [0.018, 0.094] | 0.392 [0.317, 0.493] | 0.063 [0.027, 0.111] | 1.000 [1.000, 1.000] | 0.119 [0.053, 0.199] |
| poet_disjoint | 102 | 0.000 [0.000, 0.000] | 0.458 [0.435, 0.483] | 0.357 [0.330, 0.377] | 0.360 [0.343, 0.371] | 0.069 [0.000, 0.130] | 0.461 [0.283, 0.714] | 0.078 [0.020, 0.130] | 1.000 [1.000, 1.000] | 0.145 [0.040, 0.230] |
| clean | 135 | 0.000 [0.000, 0.000] | 0.447 [0.430, 0.465] | 0.590 [0.400, 0.720] | 0.480 [0.391, 0.529] | 0.089 [0.035, 0.147] | 0.370 [0.273, 0.485] | 0.104 [0.049, 0.166] | 1.000 [1.000, 1.000] | 0.188 [0.094, 0.284] |

### lexicon lookup (train words, OOV copied), without Expert Rules post-filter, verdict scope single bayt

| set | n lines | reading exact | reading CER | state acc | state macro-F1 | wazn verdict acc | qāfiya verdict acc | broken P | broken R | broken F1 |
|---|---|---|---|---|---|---|---|---|---|---|
| full | 316 | 0.000 [0.000, 0.000] | 0.441 [0.430, 0.454] | 0.622 [0.415, 0.736] | 0.490 [0.400, 0.521] | 0.051 [0.018, 0.094] | 0.911 [0.852, 0.963] | 0.063 [0.027, 0.111] | 1.000 [1.000, 1.000] | 0.119 [0.053, 0.199] |
| poet_disjoint | 102 | 0.000 [0.000, 0.000] | 0.458 [0.435, 0.483] | 0.357 [0.330, 0.377] | 0.360 [0.343, 0.371] | 0.069 [0.000, 0.130] | 0.922 [0.875, 0.978] | 0.078 [0.020, 0.130] | 1.000 [1.000, 1.000] | 0.145 [0.040, 0.230] |
| clean | 135 | 0.000 [0.000, 0.000] | 0.447 [0.430, 0.465] | 0.590 [0.400, 0.720] | 0.480 [0.391, 0.529] | 0.089 [0.035, 0.147] | 0.948 [0.901, 1.000] | 0.104 [0.049, 0.166] | 1.000 [1.000, 1.000] | 0.188 [0.094, 0.284] |

### lexicon lookup (train words, OOV copied), with Expert Rules post-filter, verdict scope whole poem

| set | n lines | reading exact | reading CER | state acc | state macro-F1 | wazn verdict acc | qāfiya verdict acc | broken P | broken R | broken F1 |
|---|---|---|---|---|---|---|---|---|---|---|
| full | 316 | 0.000 [0.000, 0.000] | 0.441 [0.430, 0.454] | 0.622 [0.415, 0.736] | 0.490 [0.400, 0.521] | 0.051 [0.018, 0.094] | 0.392 [0.317, 0.493] | 0.063 [0.027, 0.111] | 1.000 [1.000, 1.000] | 0.119 [0.053, 0.199] |
| poet_disjoint | 102 | 0.000 [0.000, 0.000] | 0.458 [0.435, 0.483] | 0.357 [0.330, 0.377] | 0.360 [0.343, 0.371] | 0.069 [0.000, 0.130] | 0.461 [0.283, 0.714] | 0.078 [0.020, 0.130] | 1.000 [1.000, 1.000] | 0.145 [0.040, 0.230] |
| clean | 135 | 0.000 [0.000, 0.000] | 0.447 [0.430, 0.465] | 0.590 [0.400, 0.720] | 0.480 [0.391, 0.529] | 0.089 [0.035, 0.147] | 0.370 [0.273, 0.485] | 0.104 [0.049, 0.166] | 1.000 [1.000, 1.000] | 0.188 [0.094, 0.284] |

### lexicon lookup (train words, OOV copied), with Expert Rules post-filter, verdict scope single bayt

| set | n lines | reading exact | reading CER | state acc | state macro-F1 | wazn verdict acc | qāfiya verdict acc | broken P | broken R | broken F1 |
|---|---|---|---|---|---|---|---|---|---|---|
| full | 316 | 0.000 [0.000, 0.000] | 0.441 [0.430, 0.454] | 0.622 [0.415, 0.736] | 0.490 [0.400, 0.521] | 0.051 [0.018, 0.094] | 0.911 [0.852, 0.963] | 0.063 [0.027, 0.111] | 1.000 [1.000, 1.000] | 0.119 [0.053, 0.199] |
| poet_disjoint | 102 | 0.000 [0.000, 0.000] | 0.458 [0.435, 0.483] | 0.357 [0.330, 0.377] | 0.360 [0.343, 0.371] | 0.069 [0.000, 0.130] | 0.922 [0.875, 0.978] | 0.078 [0.020, 0.130] | 1.000 [1.000, 1.000] | 0.145 [0.040, 0.230] |
| clean | 135 | 0.000 [0.000, 0.000] | 0.447 [0.430, 0.465] | 0.590 [0.400, 0.720] | 0.480 [0.391, 0.529] | 0.089 [0.035, 0.147] | 0.948 [0.901, 1.000] | 0.104 [0.049, 0.166] | 1.000 [1.000, 1.000] | 0.188 [0.094, 0.284] |

### ByT5 + LoRA (byt5_r16_n316_e25), without Expert Rules post-filter, verdict scope whole poem

| set | n lines | reading exact | reading CER | state acc | state macro-F1 | wazn verdict acc | qāfiya verdict acc | broken P | broken R | broken F1 |
|---|---|---|---|---|---|---|---|---|---|---|
| full | 316 | 0.032 [0.008, 0.062] | 0.132 [0.119, 0.145] | 0.942 [0.911, 0.958] | 0.924 [0.912, 0.933] | 0.478 [0.409, 0.554] | 0.962 [0.917, 0.994] | 0.096 [0.039, 0.174] | 0.850 [0.643, 1.000] | 0.173 [0.074, 0.291] |
| poet_disjoint | 102 | 0.059 [0.000, 0.123] | 0.117 [0.099, 0.129] | 0.923 [0.913, 0.937] | 0.928 [0.912, 0.944] | 0.588 [0.500, 0.732] | 0.971 [0.939, 1.000] | 0.152 [0.050, 0.250] | 0.875 [0.800, 1.000] | 0.259 [0.095, 0.400] |
| clean | 135 | 0.052 [0.000, 0.098] | 0.131 [0.118, 0.148] | 0.936 [0.906, 0.954] | 0.922 [0.906, 0.933] | 0.467 [0.377, 0.556] | 0.970 [0.927, 1.000] | 0.148 [0.071, 0.246] | 0.857 [0.700, 1.000] | 0.253 [0.129, 0.386] |

### ByT5 + LoRA (byt5_r16_n316_e25), without Expert Rules post-filter, verdict scope single bayt

| set | n lines | reading exact | reading CER | state acc | state macro-F1 | wazn verdict acc | qāfiya verdict acc | broken P | broken R | broken F1 |
|---|---|---|---|---|---|---|---|---|---|---|
| full | 316 | 0.032 [0.008, 0.062] | 0.132 [0.119, 0.145] | 0.942 [0.911, 0.958] | 0.924 [0.912, 0.933] | 0.478 [0.409, 0.554] | 0.975 [0.931, 1.000] | 0.096 [0.039, 0.174] | 0.850 [0.643, 1.000] | 0.173 [0.074, 0.291] |
| poet_disjoint | 102 | 0.059 [0.000, 0.123] | 0.117 [0.099, 0.129] | 0.923 [0.913, 0.937] | 0.928 [0.912, 0.944] | 0.588 [0.500, 0.732] | 0.980 [0.952, 1.000] | 0.152 [0.050, 0.250] | 0.875 [0.800, 1.000] | 0.259 [0.095, 0.400] |
| clean | 135 | 0.052 [0.000, 0.098] | 0.131 [0.118, 0.148] | 0.936 [0.906, 0.954] | 0.922 [0.906, 0.933] | 0.467 [0.377, 0.556] | 0.978 [0.952, 1.000] | 0.148 [0.071, 0.246] | 0.857 [0.700, 1.000] | 0.253 [0.129, 0.386] |

### ByT5 + LoRA (byt5_r16_n316_e25), with Expert Rules post-filter, verdict scope whole poem

| set | n lines | reading exact | reading CER | state acc | state macro-F1 | wazn verdict acc | qāfiya verdict acc | broken P | broken R | broken F1 |
|---|---|---|---|---|---|---|---|---|---|---|
| full | 316 | 0.032 [0.008, 0.062] | 0.132 [0.118, 0.144] | 0.942 [0.913, 0.959] | 0.925 [0.913, 0.934] | 0.503 [0.426, 0.584] | 0.962 [0.917, 0.994] | 0.101 [0.041, 0.180] | 0.850 [0.643, 1.000] | 0.180 [0.078, 0.301] |
| poet_disjoint | 102 | 0.059 [0.000, 0.123] | 0.116 [0.098, 0.128] | 0.923 [0.913, 0.938] | 0.928 [0.913, 0.945] | 0.618 [0.536, 0.768] | 0.971 [0.939, 1.000] | 0.159 [0.050, 0.280] | 0.875 [0.800, 1.000] | 0.269 [0.095, 0.438] |
| clean | 135 | 0.052 [0.000, 0.098] | 0.129 [0.116, 0.148] | 0.937 [0.908, 0.955] | 0.924 [0.907, 0.935] | 0.489 [0.389, 0.571] | 0.970 [0.927, 1.000] | 0.154 [0.071, 0.261] | 0.857 [0.700, 1.000] | 0.261 [0.132, 0.400] |

### ByT5 + LoRA (byt5_r16_n316_e25), with Expert Rules post-filter, verdict scope single bayt

| set | n lines | reading exact | reading CER | state acc | state macro-F1 | wazn verdict acc | qāfiya verdict acc | broken P | broken R | broken F1 |
|---|---|---|---|---|---|---|---|---|---|---|
| full | 316 | 0.032 [0.008, 0.062] | 0.132 [0.118, 0.144] | 0.942 [0.913, 0.959] | 0.925 [0.913, 0.934] | 0.503 [0.426, 0.584] | 0.975 [0.931, 1.000] | 0.101 [0.041, 0.180] | 0.850 [0.643, 1.000] | 0.180 [0.078, 0.301] |
| poet_disjoint | 102 | 0.059 [0.000, 0.123] | 0.116 [0.098, 0.128] | 0.923 [0.913, 0.938] | 0.928 [0.913, 0.945] | 0.618 [0.536, 0.768] | 0.980 [0.952, 1.000] | 0.159 [0.050, 0.280] | 0.875 [0.800, 1.000] | 0.269 [0.095, 0.438] |
| clean | 135 | 0.052 [0.000, 0.098] | 0.129 [0.116, 0.148] | 0.937 [0.908, 0.955] | 0.924 [0.907, 0.935] | 0.489 [0.389, 0.571] | 0.978 [0.952, 1.000] | 0.154 [0.071, 0.261] | 0.857 [0.700, 1.000] | 0.261 [0.132, 0.400] |

## Learning curve (ByT5 + LoRA r16, 25 epochs, one random subset per size, full val, no post-filter, whole-poem verdicts)

| train lines | reading exact | reading CER | state acc | wazn verdict acc |
|---|---|---|---|---|
| 100 | 0.019 [0.006, 0.035] | 0.158 [0.143, 0.175] | 0.922 [0.875, 0.945] | 0.370 [0.297, 0.429] |
| 200 | 0.019 [0.003, 0.042] | 0.148 [0.131, 0.165] | 0.931 [0.895, 0.951] | 0.377 [0.310, 0.438] |
| 300 | 0.025 [0.009, 0.046] | 0.138 [0.122, 0.154] | 0.938 [0.904, 0.956] | 0.462 [0.392, 0.534] |
| 316 | 0.032 [0.007, 0.066] | 0.132 [0.120, 0.145] | 0.942 [0.909, 0.958] | 0.478 [0.415, 0.549] |

## Reference rows for the verdict columns (val)

| set | gold lines | share the scanner calls سليم = accuracy of always answering سليم | broken gold lines | accuracy with the gold reading |
|---|---|---|---|---|
| full | 316 | 0.937 | 20 | 1.000 (reproduced 316 / 316 on full val) |
| poet_disjoint | 102 | 0.922 | 8 | 1.000 (reproduced 316 / 316 on full val) |
| clean | 135 | 0.896 | 14 | 1.000 (reproduced 316 / 316 on full val) |

A model whose verdict accuracy is below the "always سليم" column is worse than no model on this column: the predicted readings break the metre more often than the gold readings do. The `broken` P/R/F1 columns have only a few gold positives (see `broken_gold_n`), so their intervals are wide.

## Reading the numbers

- The scanner is exact on gold readings (316 / 316 wazn verdicts reproduced), so any verdict loss comes from the predicted reading.
- The gold readings are partly template-shaped (787 of 1,328 lines); the `clean` rows are the ones to quote.
