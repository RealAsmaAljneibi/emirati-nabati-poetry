# Search matchers (O5)

Rule-based, untuned matchers (`config/matching.toml`), so all 500 poems are used. Part A: 150 hemistichs per seed, seeds (1, 2, 3), each as a full hemistich and as its second half, with a share of letters substituted, deleted or inserted; the relevant source is the poem of origin (a formulaic line shared with another poem counts as a miss). **Headline: the Recall@1 robustness curve against noise.** Intervals: bootstrap over source poems, **sampling noise only**. No verse is printed here.

Dense rows: `dense_e5` is the pretrained, frozen sentence-embedding model `intfloat/multilingual-e5-small` (mean pooling, L2-normalised cosine, prefixes "query: " / "passage: " as the model requires); nothing is fine-tuned or fitted on any split. Every corpus hemistich is one embedding; a poem's score is its best hemistich's cosine for a hemistich query, and for a whole-poem query (Part B) the mean over the query's hemistichs of the per-hemistich best cosine. `hybrid_rrf` is reciprocal rank fusion, score = sum over the two rankings of 1 / (60 + rank), of `bm25_char4` and the dense ranking. All metrics in every table: **higher is better**.

## Part A, full hemistich query: Recall@1 [95 % interval] by noise level (share of letters changed); higher is better

| system | 0 % | 5 % | 10 % | 20 % | 30 % |
|---|---|---|---|---|---|
| exact | 1.000 [1.000, 1.000] | 0.402 [0.353, 0.439] | 0.156 [0.124, 0.197] | 0.013 [0.005, 0.023] | 0.007 [0.000, 0.016] |
| winnow | 0.831 [0.793, 0.868] | 0.607 [0.560, 0.645] | 0.396 [0.350, 0.437] | 0.176 [0.136, 0.211] | 0.073 [0.044, 0.097] |
| minhash_sw | 0.640 [0.583, 0.685] | 0.498 [0.432, 0.549] | 0.336 [0.292, 0.377] | 0.162 [0.123, 0.202] | 0.058 [0.033, 0.079] |
| wordgram | 0.993 [0.985, 1.000] | 0.873 [0.837, 0.905] | 0.684 [0.635, 0.728] | 0.418 [0.370, 0.464] | 0.211 [0.168, 0.249] |
| union | 1.000 [1.000, 1.000] | 0.902 [0.879, 0.924] | 0.751 [0.708, 0.790] | 0.471 [0.428, 0.517] | 0.249 [0.199, 0.289] |
| bm25_char4 | 0.973 [0.954, 0.991] | 0.951 [0.919, 0.981] | 0.931 [0.894, 0.959] | 0.822 [0.769, 0.870] | 0.678 [0.612, 0.728] |
| dense_e5 | 1.000 [1.000, 1.000] | 0.971 [0.956, 0.985] | 0.942 [0.923, 0.961] | 0.776 [0.741, 0.810] | 0.542 [0.499, 0.581] |
| hybrid_rrf | 0.993 [0.985, 1.000] | 0.987 [0.974, 0.998] | 0.967 [0.951, 0.985] | 0.864 [0.832, 0.893] | 0.704 [0.661, 0.747] |

MRR and Recall@5 (full), higher is better:

| system | 0 % | 5 % | 10 % | 20 % | 30 % |
|---|---|---|---|---|---|
| exact | MRR 1.00, R@5 1.00 | MRR 0.40, R@5 0.40 | MRR 0.16, R@5 0.16 | MRR 0.01, R@5 0.01 | MRR 0.01, R@5 0.01 |
| winnow | MRR 0.83, R@5 0.84 | MRR 0.61, R@5 0.62 | MRR 0.40, R@5 0.40 | MRR 0.18, R@5 0.18 | MRR 0.07, R@5 0.07 |
| minhash_sw | MRR 0.64, R@5 0.64 | MRR 0.50, R@5 0.50 | MRR 0.34, R@5 0.34 | MRR 0.16, R@5 0.16 | MRR 0.06, R@5 0.06 |
| wordgram | MRR 1.00, R@5 1.00 | MRR 0.89, R@5 0.90 | MRR 0.71, R@5 0.74 | MRR 0.44, R@5 0.47 | MRR 0.22, R@5 0.23 |
| union | MRR 1.00, R@5 1.00 | MRR 0.91, R@5 0.92 | MRR 0.77, R@5 0.79 | MRR 0.49, R@5 0.51 | MRR 0.26, R@5 0.26 |
| bm25_char4 | MRR 0.99, R@5 1.00 | MRR 0.97, R@5 1.00 | MRR 0.96, R@5 0.99 | MRR 0.88, R@5 0.95 | MRR 0.74, R@5 0.82 |
| dense_e5 | MRR 1.00, R@5 1.00 | MRR 0.98, R@5 1.00 | MRR 0.96, R@5 0.97 | MRR 0.81, R@5 0.86 | MRR 0.61, R@5 0.68 |
| hybrid_rrf | MRR 1.00, R@5 1.00 | MRR 0.99, R@5 1.00 | MRR 0.98, R@5 0.99 | MRR 0.90, R@5 0.94 | MRR 0.76, R@5 0.82 |

## Part A, half hemistich query: Recall@1 [95 % interval] by noise level (share of letters changed); higher is better

| system | 0 % | 5 % | 10 % | 20 % | 30 % |
|---|---|---|---|---|---|
| exact | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| winnow | 0.149 [0.112, 0.187] | 0.093 [0.062, 0.126] | 0.053 [0.033, 0.076] | 0.024 [0.014, 0.038] | 0.007 [0.002, 0.016] |
| minhash_sw | 0.040 [0.023, 0.065] | 0.022 [0.009, 0.036] | 0.009 [0.000, 0.019] | 0.004 [0.000, 0.011] | 0.002 [0.000, 0.009] |
| wordgram | 0.707 [0.663, 0.752] | 0.520 [0.475, 0.570] | 0.338 [0.296, 0.380] | 0.180 [0.146, 0.217] | 0.089 [0.066, 0.112] |
| union | 0.707 [0.663, 0.752] | 0.527 [0.484, 0.579] | 0.344 [0.299, 0.387] | 0.189 [0.155, 0.226] | 0.093 [0.072, 0.119] |
| bm25_char4 | 0.898 [0.856, 0.934] | 0.822 [0.760, 0.863] | 0.729 [0.680, 0.772] | 0.589 [0.533, 0.634] | 0.396 [0.344, 0.451] |
| dense_e5 | 0.802 [0.767, 0.842] | 0.671 [0.622, 0.716] | 0.560 [0.511, 0.602] | 0.364 [0.318, 0.419] | 0.231 [0.200, 0.274] |
| hybrid_rrf | 0.922 [0.895, 0.943] | 0.827 [0.788, 0.856] | 0.742 [0.702, 0.780] | 0.540 [0.494, 0.592] | 0.407 [0.360, 0.455] |

MRR and Recall@5 (half), higher is better:

| system | 0 % | 5 % | 10 % | 20 % | 30 % |
|---|---|---|---|---|---|
| exact | MRR 0.00, R@5 0.00 | MRR 0.00, R@5 0.00 | MRR 0.00, R@5 0.00 | MRR 0.00, R@5 0.00 | MRR 0.00, R@5 0.00 |
| winnow | MRR 0.15, R@5 0.15 | MRR 0.09, R@5 0.09 | MRR 0.05, R@5 0.05 | MRR 0.02, R@5 0.02 | MRR 0.01, R@5 0.01 |
| minhash_sw | MRR 0.04, R@5 0.04 | MRR 0.02, R@5 0.02 | MRR 0.01, R@5 0.01 | MRR 0.00, R@5 0.00 | MRR 0.00, R@5 0.00 |
| wordgram | MRR 0.73, R@5 0.76 | MRR 0.55, R@5 0.58 | MRR 0.36, R@5 0.38 | MRR 0.19, R@5 0.21 | MRR 0.09, R@5 0.10 |
| union | MRR 0.73, R@5 0.76 | MRR 0.55, R@5 0.59 | MRR 0.36, R@5 0.38 | MRR 0.20, R@5 0.22 | MRR 0.10, R@5 0.10 |
| bm25_char4 | MRR 0.93, R@5 0.98 | MRR 0.88, R@5 0.96 | MRR 0.80, R@5 0.91 | MRR 0.67, R@5 0.77 | MRR 0.49, R@5 0.60 |
| dense_e5 | MRR 0.86, R@5 0.94 | MRR 0.74, R@5 0.82 | MRR 0.65, R@5 0.75 | MRR 0.45, R@5 0.53 | MRR 0.31, R@5 0.38 |
| hybrid_rrf | MRR 0.95, R@5 0.99 | MRR 0.88, R@5 0.94 | MRR 0.81, R@5 0.90 | MRR 0.64, R@5 0.78 | MRR 0.49, R@5 0.57 |

## Part B, echo and duplicate search: 198 query poems in groups (relevant = the rest of the group; gain 3 riwaya, 2 exchange); higher is better

| system | nDCG@10 | average precision | recall@10 |
|---|---|---|---|
| exact | 0.067 [0.033, 0.099] | 0.070 [0.037, 0.102] | 0.071 [0.035, 0.101] |
| winnow | 0.209 [0.153, 0.262] | 0.202 [0.150, 0.257] | 0.237 [0.172, 0.293] |
| minhash_sw | 0.063 [0.030, 0.089] | 0.065 [0.034, 0.090] | 0.071 [0.035, 0.101] |
| wordgram | 0.225 [0.173, 0.265] | 0.168 [0.129, 0.200] | 0.369 [0.288, 0.429] |
| union | 0.289 [0.233, 0.340] | 0.243 [0.193, 0.295] | 0.424 [0.354, 0.475] |
| bm25_char4 | 0.853 [0.812, 0.886] | 0.826 [0.781, 0.861] | 0.934 [0.894, 0.965] |
| dense_e5 | 0.268 [0.218, 0.313] | 0.242 [0.195, 0.282] | 0.409 [0.338, 0.480] |
| hybrid_rrf | 0.518 [0.463, 0.568] | 0.468 [0.414, 0.521] | 0.722 [0.652, 0.778] |

### nDCG@10 of the union by link type and by source type of the query (higher is better)

| group | queries | nDCG@10 | average precision |
|---|---|---|---|
| link type maradda | 106 | 0.258 | 0.221 |
| link type mushakah | 52 | 0.308 | 0.249 |
| link type mujarah | 36 | 0.332 | 0.269 |
| link type riwaya | 4 | 0.500 | 0.502 |
| query is a transcript | 3 | 0.333 | 0.336 |
| query is a book poem | 195 | 0.289 | 0.242 |

## Reading the results

- BM25 over character 4-grams leads both parts. In Part B it partly profits from what exchange poems share by design (the rhyme words and the theme), which the built matchers mask on purpose: BM25 measures "related", the matchers measure "reused wording with evidence spans". Part B therefore does not show BM25 to be the better reuse checker; it shows that the matchers are not a retrieval engine. Part A (same text, noised) is the fair comparison, and there the wordgram matcher is the best built one and BM25 is more robust above 10 % noise.
- Part B labels are the DS01 group ids (the owner's exchange and riwaya links), not Bu Nasser's DS05 pair labels (variant / echo / shared formula / unrelated); the gains are a stand-in until those arrive.
- A poem that shares a formulaic hemistich with a non-group poem is counted as a miss; Part A therefore under-states recall on formulaic lines.
- The frozen dense model (`dense_e5`) is strong on whole hemistichs at low noise but loses to BM25 as letters are corrupted and on half-hemistich queries: a sub-word model sees a misspelt word as new pieces, a character 4-gram index still shares most grams. Fused by RRF, the two lists are complementary in Part A (hybrid_rrf is at or near the top at every noise level). In Part B the dense ranking is close to the matchers' union and far below BM25, so fusion pulls BM25 down: for echo and duplicate search BM25 alone stays the better ranker; the hybrid is worth it for noisy known-item search. A general-domain embedding is not trained on Emirati Nabati; no fine-tuning was done.
- The wordgram matcher (and so the union) breaks score ties in an order that depends on Python's string hashing, so its rows move by up to about 0.01 between runs (PYTHONHASHSEED); bm25_char4, the dense rows and hybrid_rrf are identical across runs.
- Machine time 83 s for Part A including the indexes; the dense index took 7 s (read from the cache, device mps:0).
