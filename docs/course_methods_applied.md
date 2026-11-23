# Course methods applied

Where the methods of the Applied NLP course labs are used in this repository. Item numbers refer to the author's digest of the course
notebooks, `nlp-course-ideas-for-emirati-poetry.md` (items 1–100, labs 1–9). The digest is kept with the course material, outside the
repository. Each row links to the code that implements the method and to the report that holds its numbers. Every metric table in
`results/` states whether higher or lower is better.

## Methods in use

| course method (item) | how it is applied here | code | result |
|---|---|---|---|
| Trivial baselines first, one leaderboard (1, 37) | constant "always sound" and majority rows on every verdict table; lexicon lookup, CRF, ByT5 and hosted models on the same lines | [`pipeline/eval/fold_report.py`](../pipeline/eval/fold_report.py) | [`results/model_summary.md`](../results/model_summary.md) |
| Tokenization is a decision (2) | one frozen comparison form (NFC, tatweel and quotes removed) at train and predict time; ByT5 reads bytes, so no letter is hidden in a sub-word | [`pipeline/eval/lib.py`](../pipeline/eval/lib.py) | — |
| Character n-grams (6) | BM25 over character 4-grams and winnowing fingerprints for exact, half-line and duplicate search | [`src/emirati_poetry/similarity/`](../src/emirati_poetry/similarity/) | [`results/search_matchers.md`](../results/search_matchers.md) |
| Regex rules first on closed formats (10) | layout rules segment hemistichs; a meter-guided dynamic program handles a paragraph with no breaks | [`src/emirati_poetry/segment.py`](../src/emirati_poetry/segment.py), [`segment_meter.py`](../src/emirati_poetry/segment_meter.py) | [`results/segmentation.md`](../results/segmentation.md), [`segmentation_paragraph.md`](../results/segmentation_paragraph.md) |
| Linear-chain CRF for sequence labelling (11) | letter-state tagger with transition features, per-letter marginals as uncertainty | [`pipeline/eval/crf_baseline.py`](../pipeline/eval/crf_baseline.py) | [`results/crf_letter_states.md`](../results/crf_letter_states.md) |
| Span-level scores, not token accuracy (12) | WindowDiff and Pk for boundaries; span IoU for break localisation | [`pipeline/eval/metrics.py`](../pipeline/eval/metrics.py) | [`results/segmentation.md`](../results/segmentation.md) |
| Abstention as an answer (17, 43) | the engine's "review" tier; a threshold on calibrated P(correct) gives selective accuracy against coverage | [`pipeline/eval/uq.py`](../pipeline/eval/uq.py) | [`results/uq_reading.md`](../results/uq_reading.md) |
| Strict output format, checked apart from correctness (18, 62) | hosted-model rows score format compliance, finish reason and refusals separately | [`pipeline/eval/llm_baseline.py`](../pipeline/eval/llm_baseline.py) | [`results/llm_rows.md`](../results/llm_rows.md) |
| Transparent weighted scorer (19) | pronunciation score with fixed, published weights; fit-for-use score (quality 0.7, privacy 0.2, cost 0.1) and Pareto front | [`pipeline/eval/metrics_report.py`](../pipeline/eval/metrics_report.py) | [`results/metrics_guide.md`](../results/metrics_guide.md), [`docs/model_choice.md`](model_choice.md) |
| Behavioural invariance tests (20, 54, 88) | spelling variants, letter order and verse-line order tested as unit tests | [`tests/test_eval_invariance.py`](../tests/test_eval_invariance.py) | — |
| Failure classes (21, 22, 96) | reading error, format error, verse leak and degenerate output counted per model | [`pipeline/eval/fold_report.py`](../pipeline/eval/fold_report.py) | [`results/folds_byt5.md`](../results/folds_byt5.md) |
| Seeds and reported variation (24, 40, 95) | 5 poem folds × 3 seeds, re-seeded per run; mean, min–max and bootstrap interval with n | [`pipeline/eval/folds.py`](../pipeline/eval/folds.py), [`fold_runs.py`](../pipeline/eval/fold_runs.py) | [`results/folds_byt5.md`](../results/folds_byt5.md), [`folds_qwen3-1.7b.md`](../results/folds_qwen3-1.7b.md) |
| Guard against trivial collapse (25) | a model supports the verdict step only if half the broken and half the sound lines are right; MCC beside accuracy | [`pipeline/eval/metrics.py`](../pipeline/eval/metrics.py) | [`results/folds_byt5.md`](../results/folds_byt5.md) |
| Edit distance and robustness to noise (31, 32) | CER, metrical edit distance; errors injected at rising rates for detection and search | [`pipeline/eval/inject_errors.py`](../pipeline/eval/inject_errors.py), [`search_score.py`](../pipeline/eval/search_score.py) | [`results/error_injection.md`](../results/error_injection.md), [`search_matchers.md`](../results/search_matchers.md) |
| Macro-F1 on imbalanced labels (36) | letter states scored with per-letter accuracy and macro-F1 over moving / still / silent | [`pipeline/eval/lib.py`](../pipeline/eval/lib.py) | [`results/crf_letter_states.md`](../results/crf_letter_states.md) |
| Counterfactuals limited to pronunciation (45) | a one-symbol change that makes a line fit is reported as a print-error candidate, never applied; no word is ever substituted | [`src/emirati_poetry/wazn/kasr.py`](../src/emirati_poetry/wazn/kasr.py) | — |
| Classical-vs-neural disagreement (50) | lexicon or CRF reading against the ByT5 reading as an uncertainty signal | [`pipeline/eval/uq.py`](../pipeline/eval/uq.py) | [`results/uq_reading.md`](../results/uq_reading.md) |
| Predict before you run (58) | expected result written before each model run, outcome after | — | [`docs/experiments/MODEL_EXPERIMENT_LOG.md`](experiments/MODEL_EXPERIMENT_LOG.md) |
| Data hygiene (66) | splits by poem, poem ids disjoint across folds and test, no line text shared across splits, asserted before any number | [`pipeline/eval/folds.py`](../pipeline/eval/folds.py), [`tests/test_eval_folds.py`](../tests/test_eval_folds.py) | [`docs/knowledge/EVALUATION_PROTOCOL.md`](knowledge/EVALUATION_PROTOCOL.md) §1 |
| Seen versus unseen slices (69) | OOV rate with every table; poet-disjoint slice | [`pipeline/eval/lib.py`](../pipeline/eval/lib.py) | [`results/model_summary.md`](../results/model_summary.md) |
| Label the interval honestly (71) | every bootstrap interval is labelled "sampling noise only"; seed spread reported apart | [`pipeline/eval/report.py`](../pipeline/eval/report.py) | [`results/folds_byt5.md`](../results/folds_byt5.md) |
| Uncertainty: PRR, Brier, isotonic calibration (72–74) | u per line, higher means more likely wrong; ranking and calibration evaluated separately | [`pipeline/eval/uq.py`](../pipeline/eval/uq.py) | [`results/uq_reading.md`](../results/uq_reading.md) |
| Perplexity, sampling disagreement, CoCoA, self-consistency (75–77, 94) | the ByT5 reading model's u from token log-probabilities and from five samples | [`pipeline/eval/uq.py`](../pipeline/eval/uq.py) | [`results/uq_reading.md`](../results/uq_reading.md) |
| Out-of-domain check of uncertainty (79) | each score evaluated on the poet-disjoint slice beside the full set | [`pipeline/eval/uq.py`](../pipeline/eval/uq.py) | [`results/uq_reading.md`](../results/uq_reading.md) |
| LM-Polygraph as the tool (80) | the same estimators cross-checked in LM-Polygraph | [`pipeline/eval/uq_polygraph.py`](../pipeline/eval/uq_polygraph.py) | [`results/uq_polygraph_check.md`](../results/uq_polygraph_check.md) |
| Decoding settings recorded (92) | beam 4 for the reading model; greedy decoding and settings logged for hosted rows | [`pipeline/eval/reading_models.py`](../pipeline/eval/reading_models.py) | [`results/llm_rows.md`](../results/llm_rows.md) |
| Cost–quality table (98) | seconds and USD per 1,000 hemistichs beside quality for every model | [`pipeline/eval/metrics_report.py`](../pipeline/eval/metrics_report.py) | [`results/metrics_guide.md`](../results/metrics_guide.md), [`results/figures/score_vs_cost.png`](../results/figures/score_vs_cost.png) |
| LoRA fine-tuning (lab 4) | ByT5 (Fine-Tashkeel) + LoRA r16 on q/k/v/o for printed line → pronounced reading | [`pipeline/eval/reading_models.py`](../pipeline/eval/reading_models.py) | [`results/folds_byt5.md`](../results/folds_byt5.md) |
| Hybrid search, Topics 1 & 7 (82) | a pretrained, frozen multilingual sentence-embedding model (multilingual-e5-small, one vector per hemistich, best-hemistich cosine per poem) beside BM25 over character 4-grams, fused by reciprocal rank fusion (k = 60); nothing is fine-tuned | [`src/emirati_poetry/similarity/dense.py`](../src/emirati_poetry/similarity/dense.py), [`pipeline/eval/search_score.py`](../pipeline/eval/search_score.py) | [`results/search_matchers.md`](../results/search_matchers.md) |

## In the interface

The same methods reach the user through the local engine server [`pipeline/serve_engine.py`](../pipeline/serve_engine.py), which
connects the interface in [`ui/`](../ui/) to the engine: rule-first segmentation (item 10), the review tier as abstention (item 17),
the low-confidence flag on model readings (items 43, 50), character n-gram, embedding and hybrid search (items 6, 82) and print-error candidates that are shown,
never applied (item 45). The server binds to the local machine only, so the text never leaves the device (the privacy term of item 19's
fit-for-use score).

## Deliberately not used

Methods that would generate or complete verse are excluded by design: preference training on verdicts (item 26) and masked infilling
(item 97). Per-layer probes, integrated gradients, influence functions and CKA (items 44, 46–48) and retrieval glossing (items 83–87; the hybrid search of item 82 is in use above)
are planned for the lexicon phase (`docs/knowledge/EVALUATION_PROTOCOL.md` §10).
