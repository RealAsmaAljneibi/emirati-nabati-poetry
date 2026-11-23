# qwen3-1.7b + LoRA on the development folds (5 folds x 3 seeds)

Development pool only: 29 train + val poems, 632 lines, 5 folds by poem (`data/ds03/tables/folds.csv`). Each line is predicted by a model that never saw its poem. Test is not read. Verdicts run the predicted reading through the rule-based scanner against the poem's gold class reference (whole-poem scope). Seed spread = min–max over seeds; intervals = bootstrap over poems of the seed-mean, **sampling noise only**. Early stopping used the held-out fold, so these CERs are slightly optimistic; the final model uses a fixed epoch count (median best epoch, below).

## Folds and hygiene

| fold | poems | lines | broken lines | clean lines | poets |
|---|---|---|---|---|---|
| 0 | 5 | 118 | 5 | 56 | 4 |
| 1 | 6 | 134 | 9 | 47 | 5 |
| 2 | 6 | 130 | 3 | 56 | 4 |
| 3 | 6 | 124 | 7 | 38 | 3 |
| 4 | 6 | 126 | 13 | 60 | 3 |

Asserts passed: folds disjoint, no test poem in any fold, no development line with the text of a test line. Gold lines: 632; broken (kasr or review) 37; always answering سليم scores 0.941.

## Main configuration (r16, early stopping), without the Expert Rules post-filter; seeds [1, 2, 3]

Mark error and tolerant letter error follow the penalty scheme learnt from the owner's readings (`results/reading_patterns.md`, rulings 8, 10–12): spaces ignored; a spelling that keeps the Khalīlī string is free, a change that adds, removes or moves a symbol costs 1; which vowel mark is free, a missed sukun costs 1, an extra sukun 0.5. Tolerant metrical distance (the smaller of the distance to the gold string and to the poem's class reference) and rhyme sound (the line end with its short and long vowels) are defined in `results/metrics_guide.md` (12 Nov 2026).

| set | n | mark error (seeds) | sukun recall (seeds) | letter error, tolerant (seeds) [interval] | CER as scored: spaces and marks (seeds) [interval] | metrical edit distance (seeds) [interval] | tolerant metrical distance (seeds) [interval] | exact (seeds) | verdict acc (seeds) [interval] | MCC (seeds) | balanced acc | collapse guard passed | line-exact letter states | rhyme sound (seeds) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| full | 632 | 0.087 [0.085–0.089] | 0.872 [0.870–0.874] | 0.054 [0.052–0.056]  [0.048, 0.059] | 0.171 [0.169–0.175]  [0.163, 0.180] | 0.097 [0.096–0.097]  [0.089, 0.106] | 0.091 [0.090–0.092]  [0.083, 0.100] | 0.027 [0.022–0.032] | 0.367 [0.354–0.378]  [0.308, 0.411] | 0.10 [0.08–0.12] | 0.60 [0.58–0.62] | 0 of 3 | 0.192 [0.187–0.195] | 0.691 [0.682–0.707] |
| poet_disjoint | 22 | 0.099 [0.088–0.118] | 0.864 [0.841–0.879] | 0.066 [0.057–0.074]  [0.066, 0.066] | 0.190 [0.180–0.200]  [0.190, 0.190] | 0.114 [0.109–0.117]  [0.114, 0.114] | 0.102 [0.092–0.109]  [0.102, 0.102] | 0.000 [0.000–0.000] | 0.182 [0.136–0.227]  [0.182, 0.182] | -0.07 [-0.40–0.12] | 0.43 [0.10–0.62] | 0 of 3 | 0.106 [0.091–0.136] | 0.606 [0.545–0.682] |
| clean | 257 | 0.088 [0.087–0.090] | 0.869 [0.867–0.871] | 0.050 [0.047–0.054]  [0.044, 0.058] | 0.168 [0.163–0.173]  [0.158, 0.182] | 0.097 [0.094–0.098]  [0.085, 0.108] | 0.091 [0.088–0.093]  [0.080, 0.102] | 0.038 [0.031–0.051] | 0.402 [0.385–0.428]  [0.327, 0.459] | 0.13 [0.12–0.14] | 0.62 [0.61–0.63] | 0 of 3 | 0.217 [0.206–0.230] | 0.674 [0.646–0.689] |

Reference: always answering سليم scores 0.922 verdict accuracy and MCC 0 on the full set; 20 broken lines among 257. A model passes the collapse guard only if at least half of the broken and half of the sound lines are right.

## Main configuration (r16, early stopping), with the Expert Rules post-filter; seeds [1, 2, 3]

Mark error and tolerant letter error follow the penalty scheme learnt from the owner's readings (`results/reading_patterns.md`, rulings 8, 10–12): spaces ignored; a spelling that keeps the Khalīlī string is free, a change that adds, removes or moves a symbol costs 1; which vowel mark is free, a missed sukun costs 1, an extra sukun 0.5. Tolerant metrical distance (the smaller of the distance to the gold string and to the poem's class reference) and rhyme sound (the line end with its short and long vowels) are defined in `results/metrics_guide.md` (12 Nov 2026).

| set | n | mark error (seeds) | sukun recall (seeds) | letter error, tolerant (seeds) [interval] | CER as scored: spaces and marks (seeds) [interval] | metrical edit distance (seeds) [interval] | tolerant metrical distance (seeds) [interval] | exact (seeds) | verdict acc (seeds) [interval] | MCC (seeds) | balanced acc | collapse guard passed | line-exact letter states | rhyme sound (seeds) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| full | 632 | 0.086 [0.083–0.088] | 0.875 [0.873–0.879] | 0.054 [0.053–0.056]  [0.049, 0.059] | 0.171 [0.168–0.173]  [0.163, 0.179] | 0.095 [0.095–0.096]  [0.088, 0.105] | 0.089 [0.089–0.090]  [0.081, 0.099] | 0.027 [0.022–0.032] | 0.392 [0.378–0.402]  [0.332, 0.443] | 0.10 [0.09–0.12] | 0.60 [0.59–0.62] | 0 of 3 | 0.199 [0.195–0.203] | 0.687 [0.680–0.701] |
| poet_disjoint | 22 | 0.098 [0.087–0.115] | 0.869 [0.848–0.879] | 0.065 [0.057–0.074]  [0.065, 0.065] | 0.190 [0.181–0.198]  [0.190, 0.190] | 0.117 [0.112–0.120]  [0.117, 0.117] | 0.105 [0.095–0.112]  [0.105, 0.105] | 0.000 [0.000–0.000] | 0.182 [0.136–0.227]  [0.182, 0.182] | -0.07 [-0.40–0.12] | 0.43 [0.10–0.62] | 0 of 3 | 0.106 [0.091–0.136] | 0.576 [0.545–0.636] |
| clean | 257 | 0.087 [0.083–0.091] | 0.873 [0.865–0.880] | 0.050 [0.046–0.055]  [0.044, 0.058] | 0.167 [0.161–0.174]  [0.157, 0.181] | 0.095 [0.091–0.098]  [0.084, 0.107] | 0.089 [0.085–0.091]  [0.080, 0.102] | 0.038 [0.031–0.051] | 0.428 [0.420–0.444]  [0.344, 0.489] | 0.15 [0.13–0.16] | 0.63 [0.62–0.64] | 0 of 3 | 0.224 [0.214–0.233] | 0.671 [0.638–0.693] |

Reference: always answering سليم scores 0.922 verdict accuracy and MCC 0 on the full set; 20 broken lines among 257. A model passes the collapse guard only if at least half of the broken and half of the sound lines are right.

## Baselines on the same folds (deterministic given a fold, so no seed spread)

| model | CER | metrical edit distance | verdict acc | MCC | balanced acc | line-exact letter states |
|---|---|---|---|---|---|---|
| always سليم | n/a | n/a | 0.941 | 0.00 | 0.50 | n/a |
| lexicon lookup | 0.435 | 0.660 | 0.040 | 0.01 | 0.50 | n/a |
| feature CRF (letter states) | n/a | n/a | n/a | n/a | n/a | 0.138 |

### Letter-state task (CRF): the same predictions, three ways

| view | value |
|---|---|
| per-letter accuracy (17215 printed letters) | 0.896 |
| macro F1 over moving / still / silent (a fourth state, doubled, has 3 letters and is left out) | 0.881 (moving 0.86, still 0.81, silent 0.98) |
| lines with at most 1 / 2 / 3 wrong letters | 0.296 / 0.494 / 0.672 |
| lines with every letter right (the harsh view above) | 0.138 |

A line of about 30 letters has 30 chances to be wrong, so line-exact is low even when 9 letters in 10 are right. The headline for this task is the per-letter accuracy with the macro F1, against the baseline of always giving a letter its most frequent state (learnt on the other folds; 0.766).

## Seeded learning curve (nested training subsets per seed, same 5 folds, no post-filter)

| training lines per fold (of about 506) | seeds | CER | metrical edit distance | verdict acc | MCC |
|---|---|---|---|---|---|
| all | 3 | 0.171 [0.169–0.175] | 0.097 [0.096–0.097] | 0.367 [0.354–0.378] | 0.10 [0.08–0.12] |

## By line length (gold reading length terciles; seed 1)

| bucket | lines | CER | metrical edit distance | verdict acc |
|---|---|---|---|---|
| short (≤35 / ≤37 / longer letters) | 281 | 0.178 | 0.103 | 0.367 |
| middle (≤35 / ≤37 / longer letters) | 144 | 0.156 | 0.088 | 0.375 |
| long (≤35 / ≤37 / longer letters) | 207 | 0.174 | 0.096 | 0.324 |

## Cost and early stopping

- Best epoch over the 15 runs: median 6, range 2–16 (patience 3, maximum 30). A fixed-epoch run of this model would use 6 epochs; the final model is ByT5 (`results/folds_byt5.md`).
- Training time per run: mean 1068 s on the Apple M4 Max (MPS). Beam-4 decoding: 2.02 s per hemistich.

## Failure classes (no post-filter, summed over seeds)

- verse leak (output letters are not an alignment of the printed letters): 4 of 1896
- degenerate (much longer than the gold reading, or repeated): 53 of 1896
- readings carrying an R1/R2/F1 flag (what the post-filter removes): 259 of 1896
