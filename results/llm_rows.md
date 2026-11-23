# Hosted LLM rows beside the learned models, on the same 100 validation lines

The 100 lines are the seeded sample `llm_baseline.py` sends (validation split, development pool; test is never sent). Zero-shot: the printed hemistich and the task statement; few-shot: five training examples chosen by character 3-gram overlap. No owner lexicon is given to any hosted model. The learned models' rows are their out-of-fold predictions for the same lines (each line predicted by a model that never saw its poem), seed mean with min–max in brackets. Metrics as in `results/folds_byt5.md`: the penalty scheme of `results/reading_patterns.md` for letters and marks, CER as scored on the raw string, metrical edit distance on the Khalīlī string, verdict accuracy by the whole-poem scan. Intervals: bootstrap over poems, **sampling noise only**. An empty hosted answer (refusal or cut-off) is scored as an empty reading and counted in the column. Tolerant metrical distance and rhyme sound (12 Nov 2026) are explained in `results/metrics_guide.md`.

Lines with a gold verdict: 100 of 100; broken (kasr or review): 8; always answering سليم scores 0.920.

## Hosted models

| row | n | empty answers | mark error | sukun recall | letter error, tolerant [interval] | CER as scored: spaces and marks [interval] | metrical edit distance [interval] | tolerant metrical distance [interval] | exact | verdict acc [interval] | MCC | rhyme sound |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| claude-fable-5-1 few-shot | 100 | 93 (93 refused, 0 cut off) | 0.070 | 0.921 | 0.778  [0.733, 0.824] | 0.949  [0.906, 0.982] | 0.220  [0.040, 0.556] | 0.196  [0.021, 0.531] | 0.010 | 0.030  [0.000, 0.060] | -0.16 | 0.060 |
| claude-haiku-5-5 few-shot | 100 | 0 | 0.096 | 0.863 | 0.026  [0.020, 0.034] | 0.183  [0.164, 0.202] | 0.095  [0.080, 0.109] | 0.091  [0.076, 0.106] | 0.000 | 0.290  [0.213, 0.369] | 0.09 | 0.740 |
| claude-opus-5-5 few-shot | 100 | 0 | 0.051 | 0.938 | 0.017  [0.009, 0.024] | 0.118  [0.102, 0.132] | 0.064  [0.049, 0.077] | 0.058  [0.044, 0.072] | 0.040 | 0.570  [0.474, 0.661] | 0.17 | 0.870 |
| claude-sonnet-5-5 few-shot | 100 | 0 | 0.073 | 0.909 | 0.014  [0.009, 0.021] | 0.141  [0.122, 0.161] | 0.089  [0.068, 0.107] | 0.082  [0.062, 0.103] | 0.000 | 0.370  [0.278, 0.473] | 0.13 | 0.790 |
| gemini-pro-latest few-shot | 100 | 0 | 0.047 | 0.936 | 0.019  [0.010, 0.034] | 0.141  [0.104, 0.197] | 0.063  [0.041, 0.089] | 0.059  [0.038, 0.084] | 0.050 | 0.620  [0.523, 0.725] | 0.20 | 0.880 |
| gpt-5.6-luna few-shot | 100 | 0 | 0.083 | 0.895 | 0.023  [0.015, 0.030] | 0.175  [0.155, 0.193] | 0.083  [0.065, 0.102] | 0.081  [0.063, 0.097] | 0.000 | 0.320  [0.235, 0.416] | 0.10 | 0.830 |
| kimi-k3.1-pro few-shot (partial: 98 of 100 asked) | 98 | 0 | 0.069 | 0.904 | 0.017  [0.011, 0.022] | 0.140  [0.120, 0.160] | 0.076  [0.057, 0.096] | 0.073  [0.055, 0.093] | 0.020 | 0.388  [0.298, 0.489] | 0.12 | 0.806 |
| claude-fable-5-1 zero-shot | 100 | 78 (78 refused, 0 cut off) | 0.259 | 0.500 | 0.645  [0.569, 0.714] | 0.838  [0.779, 0.901] | 0.107  [0.079, 0.133] | 0.107  [0.079, 0.133] | 0.000 | 0.020  [0.000, 0.045] | 0.04 | 0.150 |
| claude-haiku-5-5 zero-shot | 100 | 0 | 0.266 | 0.459 | 0.038  [0.031, 0.043] | 0.318  [0.300, 0.338] | 0.120  [0.103, 0.135] | 0.119  [0.101, 0.134] | 0.000 | 0.180  [0.108, 0.260] | 0.12 | 0.540 |
| claude-opus-5-5 zero-shot | 100 | 0 | 0.209 | 0.623 | 0.038  [0.029, 0.045] | 0.281  [0.260, 0.302] | 0.101  [0.083, 0.120] | 0.097  [0.079, 0.115] | 0.000 | 0.230  [0.161, 0.307] | 0.06 | 0.810 |
| claude-sonnet-5-5 zero-shot | 100 | 0 | 0.254 | 0.516 | 0.045  [0.030, 0.060] | 0.312  [0.290, 0.334] | 0.113  [0.094, 0.129] | 0.112  [0.091, 0.129] | 0.000 | 0.140  [0.097, 0.189] | 0.10 | 0.730 |
| gemini-pro-latest zero-shot | 100 | 0 | 0.245 | 0.541 | 0.076  [0.053, 0.104] | 0.454  [0.365, 0.577] | 0.144  [0.107, 0.181] | 0.140  [0.105, 0.178] | 0.000 | 0.240  [0.159, 0.317] | 0.06 | 0.720 |
| gpt-5.6-luna zero-shot | 100 | 0 | 0.278 | 0.458 | 0.038  [0.032, 0.046] | 0.307  [0.288, 0.327] | 0.121  [0.099, 0.141] | 0.118  [0.098, 0.136] | 0.000 | 0.160  [0.105, 0.232] | 0.01 | 0.540 |
| kimi-k3.1-pro zero-shot | 100 | 20 (0 refused, 20 cut off) | 0.281 | 0.464 | 0.187  [0.111, 0.260] | 0.460  [0.386, 0.531] | 0.121  [0.103, 0.138] | 0.117  [0.099, 0.134] | 0.000 | 0.070  [0.034, 0.114] | -0.08 | 0.530 |

## Learned models and baselines on the same lines (out-of-fold)

| row | n | empty answers | mark error | sukun recall | letter error, tolerant [interval] | CER as scored: spaces and marks [interval] | metrical edit distance [interval] | tolerant metrical distance [interval] | exact | verdict acc [interval] | MCC | rhyme sound |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| byt5 + LoRA r16, out-of-fold, seeds [1, 2, 3] | 100 |  | 0.066 [0.064–0.067] | 0.902 [0.901–0.903] | 0.016 [0.014–0.018]  [0.010, 0.023] | 0.129 [0.128–0.130]  [0.115, 0.142] | 0.072 [0.070–0.075]  [0.056, 0.086] | 0.069 [0.067–0.071]  [0.052, 0.084] | 0.027 [0.010–0.040] | 0.507 [0.460–0.530]  [0.407, 0.601] | 0.17 [0.10–0.21] | 0.787 [0.770–0.800] |
| qwen3-1.7b + LoRA r16, out-of-fold, seeds [1, 2, 3] | 100 |  | 0.092 [0.090–0.093] | 0.866 [0.861–0.869] | 0.049 [0.041–0.053]  [0.039, 0.060] | 0.171 [0.163–0.178]  [0.154, 0.189] | 0.106 [0.103–0.112]  [0.085, 0.128] | 0.102 [0.099–0.108]  [0.080, 0.123] | 0.030 [0.020–0.040] | 0.360 [0.280–0.410]  [0.256, 0.457] | 0.10 [0.07–0.13] | 0.693 [0.660–0.730] |
| lexicon baseline, out-of-fold | 100 |  | 0.524 | 0.251 | 0.058  [0.044, 0.076] | 0.433  [0.418, 0.448] | 0.648  [0.606, 0.684] | 0.646  [0.601, 0.682] | 0.000 | 0.040  [0.009, 0.086] | 0.00 | 0.050 |
| print as is (no change) | 100 |  | 0.701 | 0.017 | 0.036  [0.029, 0.042] | 0.520  [0.509, 0.529] | 0.940  [0.921, 0.956] | 0.940  [0.921, 0.955] | 0.000 | 0.030  [0.000, 0.075] | 0.00 | 0.000 |

Rows are added as the saved answer files appear; OpenAI and Kimi rows are missing until their accounts have credit (11 Nov 2026).
Refusals are the API's own stop reason (`refusal`), returned before any text: on 11 Nov 2026 Claude Fable 5.1 refused 78 of 100 zero-shot and 93 of 100 few-shot prompts, while Opus 5.5 and Sonnet 5.5 answered the same prompts; the refusal also fires on the system text with an English test sentence and is not tied to a poem line (`docs/plans/2026-11-10_model_candidates.md`, 11 Nov). The Fable row is therefore a format-compliance result, not a reading result.
