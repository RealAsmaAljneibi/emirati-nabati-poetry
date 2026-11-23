# byt5 + LoRA on the development folds (5 folds x 3 seeds)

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
| full | 632 | 0.062 [0.060–0.065] | 0.906 [0.904–0.908] | 0.022 [0.021–0.022]  [0.018, 0.026] | 0.124 [0.121–0.126]  [0.115, 0.131] | 0.071 [0.069–0.073]  [0.063, 0.079] | 0.067 [0.064–0.070]  [0.058, 0.076] | 0.047 [0.043–0.052] | 0.492 [0.478–0.511]  [0.427, 0.545] | 0.15 [0.14–0.17] | 0.66 [0.65–0.68] | 0 of 3 | 0.319 [0.294–0.334] | 0.759 [0.747–0.767] |
| poet_disjoint | 22 | 0.066 [0.044–0.092] | 0.903 [0.872–0.929] | 0.016 [0.014–0.019]  [0.016, 0.016] | 0.121 [0.111–0.134]  [0.121, 0.121] | 0.056 [0.040–0.075]  [0.056, 0.056] | 0.053 [0.036–0.073]  [0.053, 0.053] | 0.000 [0.000–0.000] | 0.500 [0.318–0.636]  [0.500, 0.500] | 0.23 [0.15–0.29] | 0.76 [0.67–0.83] | 2 of 3 | 0.348 [0.227–0.455] | 0.803 [0.773–0.818] |
| clean | 257 | 0.065 [0.061–0.070] | 0.901 [0.895–0.906] | 0.017 [0.017–0.018]  [0.013, 0.023] | 0.123 [0.121–0.127]  [0.114, 0.133] | 0.073 [0.069–0.078]  [0.064, 0.083] | 0.069 [0.065–0.075]  [0.061, 0.078] | 0.048 [0.039–0.054] | 0.490 [0.467–0.506]  [0.405, 0.553] | 0.21 [0.20–0.23] | 0.70 [0.69–0.72] | 0 of 3 | 0.320 [0.284–0.350] | 0.772 [0.763–0.778] |

Reference: always answering سليم scores 0.922 verdict accuracy and MCC 0 on the full set; 20 broken lines among 257. A model passes the collapse guard only if at least half of the broken and half of the sound lines are right.

## Main configuration (r16, early stopping), with the Expert Rules post-filter; seeds [1, 2, 3]

Mark error and tolerant letter error follow the penalty scheme learnt from the owner's readings (`results/reading_patterns.md`, rulings 8, 10–12): spaces ignored; a spelling that keeps the Khalīlī string is free, a change that adds, removes or moves a symbol costs 1; which vowel mark is free, a missed sukun costs 1, an extra sukun 0.5. Tolerant metrical distance (the smaller of the distance to the gold string and to the poem's class reference) and rhyme sound (the line end with its short and long vowels) are defined in `results/metrics_guide.md` (12 Nov 2026).

| set | n | mark error (seeds) | sukun recall (seeds) | letter error, tolerant (seeds) [interval] | CER as scored: spaces and marks (seeds) [interval] | metrical edit distance (seeds) [interval] | tolerant metrical distance (seeds) [interval] | exact (seeds) | verdict acc (seeds) [interval] | MCC (seeds) | balanced acc | collapse guard passed | line-exact letter states | rhyme sound (seeds) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| full | 632 | 0.060 [0.058–0.063] | 0.910 [0.909–0.913] | 0.022 [0.021–0.022]  [0.018, 0.025] | 0.123 [0.120–0.125]  [0.114, 0.131] | 0.068 [0.065–0.071]  [0.061, 0.076] | 0.064 [0.061–0.068]  [0.056, 0.073] | 0.049 [0.044–0.054] | 0.525 [0.502–0.547]  [0.456, 0.578] | 0.17 [0.15–0.19] | 0.68 [0.66–0.70] | 2 of 3 | 0.334 [0.302–0.353] | 0.759 [0.747–0.771] |
| poet_disjoint | 22 | 0.065 [0.044–0.092] | 0.905 [0.872–0.929] | 0.016 [0.014–0.019]  [0.016, 0.016] | 0.121 [0.111–0.134]  [0.121, 0.121] | 0.056 [0.040–0.075]  [0.056, 0.056] | 0.053 [0.036–0.073]  [0.053, 0.053] | 0.000 [0.000–0.000] | 0.500 [0.318–0.636]  [0.500, 0.500] | 0.23 [0.15–0.29] | 0.76 [0.67–0.83] | 2 of 3 | 0.348 [0.227–0.455] | 0.788 [0.773–0.818] |
| clean | 257 | 0.063 [0.060–0.067] | 0.906 [0.902–0.910] | 0.017 [0.017–0.018]  [0.013, 0.023] | 0.122 [0.120–0.126]  [0.113, 0.133] | 0.070 [0.066–0.075]  [0.062, 0.080] | 0.066 [0.062–0.072]  [0.059, 0.076] | 0.049 [0.043–0.054] | 0.521 [0.498–0.541]  [0.435, 0.584] | 0.23 [0.21–0.25] | 0.71 [0.70–0.73] | 1 of 3 | 0.333 [0.292–0.370] | 0.770 [0.755–0.778] |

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
| 100 | 3 | 0.151 [0.148–0.154] | 0.089 [0.086–0.091] | 0.392 [0.380–0.411] | 0.12 [0.10–0.12] |
| 200 | 3 | 0.140 [0.135–0.145] | 0.081 [0.078–0.084] | 0.421 [0.403–0.441] | 0.13 [0.11–0.15] |
| 300 | 3 | 0.134 [0.132–0.136] | 0.078 [0.076–0.080] | 0.449 [0.435–0.470] | 0.15 [0.12–0.18] |
| all | 3 | 0.124 [0.121–0.126] | 0.071 [0.069–0.073] | 0.492 [0.478–0.511] | 0.15 [0.14–0.17] |

## By line length (gold reading length terciles; seed 1)

| bucket | lines | CER | metrical edit distance | verdict acc |
|---|---|---|---|---|
| short (≤35 / ≤37 / longer letters) | 281 | 0.130 | 0.083 | 0.445 |
| middle (≤35 / ≤37 / longer letters) | 144 | 0.110 | 0.055 | 0.521 |
| long (≤35 / ≤37 / longer letters) | 207 | 0.131 | 0.073 | 0.493 |

## Cost and early stopping

- Best epoch over the 15 runs: median 12, range 7–24 (patience 3, maximum 30). **The final model will be trained for 12 epochs, fixed.**
- Training time per run: mean 434 s on the Apple M4 Max (MPS). Beam-4 decoding: 0.09 s per hemistich.

## Failure classes (no post-filter, summed over seeds)

- verse leak (output letters are not an alignment of the printed letters): 0 of 1896
- degenerate (much longer than the gold reading, or repeated): 39 of 1896
- readings carrying an R1/R2/F1 flag (what the post-filter removes): 258 of 1896
