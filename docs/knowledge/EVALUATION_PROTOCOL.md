# Evaluation protocol: folds, seeds and uncertainty quantification `[OWN 10 Nov 2026]`

The one place for how learned models and scored outputs are evaluated in this project. Decision record: ADR-0008. The scan rules
(what a sound line is) live in `METHODOLOGY.md`; the evaluation hard rules of 5 Nov (the test split is never looked at while tuning
and is reported once, every result on all lines and on the untouched lines, the two weak poems ZAY-0149 and TAN-0045 reported with
and without, no LLM in the engine) live in METHODOLOGY §1 and are not repeated here. This file adds the protocol that Asma approved
on 10 Nov 2026 after the question "are we going to use cross-validation folds and different seeds to increase the number of data?".

**The short answer that this protocol writes down:** folds and seeds do not add data; they make the numbers trustworthy. Data grows
only through Asma's readings and, as a marked ablation, through silver drafts that are never gold.

Course sources: the items quoted as (item n) are from Asma's notebook digest `nlp-course-ideas-for-emirati-poetry.md`
(items 1–100; NLP course labs 1–9, Applied NLP MAAI). Items are adopted only where they fit a critic that never composes verse.

## 1. Data, splits and folds
- Splits are DS01's, by poem (ADR-0006). Gold on 10 Nov: train 15 poems / 316 lines, val 14 / 316, test 29 / 694 scanned
  (plus the 2 excluded epigraph lines of MIT-0107). The test poems are never in any fold.
- **Folds.** The train and val poems together (29 poems, 632 lines) are the development pool. They are cut into **5 folds by poem**:
  each poem sits in exactly one held-out fold; folds are balanced on line count and each fold mixes the three poets where possible.
  The assignment is written once (`data/ds03/tables/folds.csv`, seed 1) and frozen with the gold at the re-freeze tag; it is never
  recut to improve a number.
- **Slices** stay as reporting slices inside every set: `full`, `poet_disjoint` (poems whose poet has no poem in training),
  `clean` (the untouched readings; 525 on 10 Nov). Per-poet rows (Zayed, Bin Mitrif, Bin Tannaf) where n allows.
- **Hygiene asserts** (items 37, 66), run before any number is printed: poem ids disjoint across folds and against test; no two
  lines with the same normalised text across splits; the label and verdict distribution printed per split and per fold; the constant
  and majority baselines on every table so a flattering split is seen (the sorted-test-set trap).

## 2. Seeds
- Every learned configuration runs with **3 seeds** (1, 2, 3); the process re-seeds before every run (item 95). Tables show mean,
  min–max over seeds and the bootstrap interval, with n (items 24, 40). A run that fails is reported as failed, never as 0.
- **Learning curve**: 100, 200, 300 and all lines, nested subsets per seed, 3 seeds per size. The curve of 5 Nov (one draw per size)
  is replaced by this one.

## 3. Model selection, training and the single test run
1. Configuration search: each candidate configuration is trained on 4 folds and scored on the 5th, all 5 folds, 1 seed; the selection
   criterion is the mean held-out reading CER. Nothing in this step sees test.
2. The chosen configuration: 5 folds × 3 seeds. Early stopping on the held-out fold's CER with patience 3, best checkpoint only,
   unique run names (item 70). This replaces the fixed 12 / 25 epochs of 5 Nov.
3. Final model: trained on all 632 development lines, 3 seeds; **scored on test once per seed**, all three in one table produced
   once. After that table nothing is retrained or re-run on test. A later model gets its own single table.
4. Out-of-fold predictions on the development pool (step 2) are the material for calibration (§6.2) and for the error analysis;
   test predictions are never used to fit anything.

## 4. Metrics
Already in the harness (`pipeline/eval/`): reading CER and exact match; letter-state accuracy and macro-F1 (silver labels, stated so);
verdict accuracy in poem scope and single-verse-line scope; broken-line precision, recall, F1; OOV rate with every result.
Added by this protocol:
- **Span-level F1 for break spans** (item 12), not letter accuracy: most letters are ordinary and letter accuracy flatters everyone.
- **Collapse guard** (item 25): a model "supports the verdict step" only if at least half of the broken lines *and* half of the sound
  lines are right. The constant "always sound" row is printed on every verdict table (it scored 0.937 on val on 5 Nov).
- **Length buckets** (item 89): accuracy by hemistich length, including lengths longer than any training line.
- **Cost** (item 98): seconds per hemistich for every method, so the latency of the interface is known.
- **Failure classes** (items 21, 22, 96): reading error, format error, verse leak (an output that is not an alignment of the printed
  letters; the Expert Rules post-filter rejects it, and the count is reported), degenerate output (repeats, longer than the line).

### 4.1 One headline metric per task `[OWN 10 Nov 2026: "a different one per task and a suitable one"]`
Each task keeps its standard metric (first column) and adds one headline metric chosen for the shape of its errors (second column).

| Task | Standard, already planned | Headline metric added, and why it fits |
|---|---|---|
| O1 segmentation | boundary F1, hemistich exact match | **WindowDiff** (with Pk): a boundary a few characters off is a near miss, not a total miss; OCR line breaks make such misses common. Two modes: by layout (breaks and gaps) and, for a paragraph with none, **by the meter** (§12), scored on the exact word and within one word. |
| O2 normaliser | pair precision / recall | **B-cubed F1 over variant clusters**: variants form clusters (hamza, ة/ه, ى/ي), and B-cubed scores each word's cluster for purity and completeness; plus the downstream delta in rhyme false alarms. |
| O3 reading step (printed line → reading) | reading CER, exact match | **Tolerant letter error** and **mark error** (10 Nov 2026, rulings 8, 10, 11, 12): spaces are ignored; each letter or mark difference costs what the owner's own readings say it is worth, on the principle that a spelling which keeps the Khalili string is free and a change that adds, removes or moves a symbol is an error. The counts behind the scheme are in `results/reading_patterns.md` (script `pipeline/eval/reading_patterns.py`), the licensed edge vowel letters in `results/vowel_licences.md`, the costs in `pipeline/eval/letters.py`. Beside them the **metrical edit distance**: the normalised edit distance between the Khalili string of the predicted reading and that of the gold reading. CER counts every letter; this counts only what the meter hears. The 5 Nov result (CER 0.13, verdicts wrong) is exactly the gap this metric shows. **Tolerant metrical distance** (owner, 12 Nov 2026): the smaller of that distance and the distance to the nearest string the poem's class accepts (first hemistichs against the poem's first hemistichs, second against second, as the engine's class reference), so a reading that fits the poem's meter is not charged for differing from the gold string on a broken gold line; on sound gold lines the two coincide. **Rhyme sound** (owner, 12 Nov 2026): the share of lines whose predicted reading ends in the same rhyme tail as the gold, the tail taken with its short and long vowels (`pipeline/eval/poem_metrics.py`). Every metric with its direction (higher or lower is better) is listed in `results/metrics_guide.md` (`pipeline/eval/metrics_report.py`), with charts in `results/figures/`. |
| O3 verdict step | verdict accuracy, broken-line P / R / F1 | **Matthews correlation** on sound vs break (the constant "always sound" scores 0), with balanced accuracy beside it; for break localisation, **span IoU** in symbols between the predicted and the gold break span. |
| Letter states (silver) | accuracy, macro-F1 | **Per-letter accuracy with macro-F1 over moving / still / silent**, against the baseline of each letter's most frequent state. Line-level exact match of the state string stays as the harsh view (one wrong state breaks the meter), but a line has about 30 letters, so it is low even at 0.90 per letter (11 Nov 2026). |
| O3 pronunciation correction (interface, later) | acceptance rate | **HTER** (human-targeted edit rate): the edits Asma makes to a suggested reading to reach her confirmed one, in characters per line; the direct measure of effort saved. |
| O4 rhyme | rawī accuracy per poem | **Average precision for breach detection** on the swapped-rhyme copies, with the **false-alarm rate on legitimate variants at recall 0.9**: breaches are rare, so a precision–recall summary beats accuracy. |
| O5 exact / half-line / duplicate search | MRR, Recall@k | **nDCG@10 with graded relevance** (variant / echo / shared formula / unrelated, Bu Nasser's labels) for echo search; a **Recall@1 robustness curve against noise level** for exact and half-line search; average precision for duplicates. |
| O6 semantic similarity | pair accuracy | **Average precision** (positives are rare); Spearman correlation if the labels are graded. |
| Poem level (owner-facing) | sound-line share | **Balance-band agreement** between predicted and gold band per poem, exact and off-by-one: the unit Asma reads. |
| O8 LLM comparison | the same test sets | **Paired delta with a bootstrap interval** on the same lines, plus format compliance, tokens per letter and cost per hemistich. |
| Uncertainty (all models) | PRR, Brier | **Risk–coverage AUC** (selective risk against coverage) and ECE, both in LM-Polygraph (§6.4). |
| DS04 gharadh (December) | accuracy | macro-F1 with per-class recall; no agreement statistic. |

## 5. Confidence intervals, and what each one covers (item 71)
- Bootstrap by poem, 1,000 draws, 95 %. Label on every table: **"sampling noise only"**.
- Training noise: the seed spread of §2. Label noise: the readings follow a phonetic rule system under expert supervision, so there
  is one labelling; no double annotation and no agreement statistic (project rule).
- A difference between two rows counts only when the intervals do not overlap or a paired bootstrap on the difference excludes zero
  (item 8). Report n with every number; with 29 test poems, accuracy moves in visible steps.

## 6. Uncertainty quantification (items 43, 50, 72–81, 94)
Uncertainty is a score **u per line, higher means more likely wrong** (item 72). Ranking and calibration are evaluated separately.
The correctness event is stated with each table: primary, *the verdict of the predicted reading equals the gold verdict*; secondary,
*the predicted reading equals the gold reading* (CER 0).

### 6.1 Scores
| Source | u | Items |
|---|---|---|
| ByT5 reading model | mean token negative log-probability of the decoded reading (the perplexity baseline, zero cost) | 75, 93 |
| ByT5, sampling | disagreement among 5 samples at temperature 1: mean pairwise normalised edit distance; exact match replaces the NLI model because readings are discrete strings; per-letter vote agreement; "any of five right" is the oracle ceiling and the vote-to-oracle gap is the selector headroom | 76, 94 |
| ByT5, combined | CoCoA = mean negative log-probability × mean disagreement | 77 |
| CRF letter-state tagger | 1 − the smallest per-letter marginal of the line, and the mean per-letter entropy | 11 |
| Lexicon baseline | share of out-of-vocabulary words in the line | 69 |
| Classical vs neural | disagreement between the lexicon or CRF reading and the ByT5 reading; accuracy reported on agreed and on disagreed lines | 50 |
| Engine | whether the predicted reading carries a hard-check flag (R1, R2, R3, F1) and its symbol distance to the class reference | METHODOLOGY §5, §9 |
| Hidden-state probe (later, optional) | ridge probe on mean hidden states predicting "wrong", layer chosen out-of-fold on development data only; label-budget curve 10 / 25 / 50 / 100 / 200 | 78 |

### 6.2 Evaluation of u
- **Ranking:** prediction–rejection curves with the oracle and the random line, rejection up to 50 %; the Prediction–Rejection Ratio
  PRR = (area of the method − random) / (oracle − random) (items 72, 73).
- **Calibration:** an isotonic, decreasing map from u to P(correct), fitted on the out-of-fold development predictions and evaluated
  on test; Brier score and a 5-bin reliability diagram (item 74). Temperature scaling where the score is a softmax (item 43). Expected
  calibration error is reported with the warning that a few hundred lines give noisy bins.
- **Out of domain:** every score is also evaluated on the poet-disjoint slice; in-domain and out-of-domain PRR side by side.
  Supervised scores are expected to transfer worst (item 79).
- **One running example** (item 81): one line, by id, followed through every score with raw u and calibrated P(correct) in one table.

### 6.3 Abstention
- The threshold is set on the calibrated P(correct) using the development folds, for a target of 0.9 of the retained verdicts being
  right; it is then applied once on test. Reported as selective accuracy against coverage and as the abstention rate (items 17, 43).
- Abstaining is the interface's "review" tier. Abstention never edits a reading and never changes a verdict of the engine; it only
  says how far the predicted reading can be trusted.

### 6.4 The tool: LM-Polygraph `[OWN 10 Nov 2026: "this is the quantification i wanna clone"]`
Cloned on 10 Nov 2026 to `third_party/lm-polygraph/` (MIT licence, MBZUAI; git-ignored, reference code, not ours; `pip install
lm-polygraph` for use, Python ≥ 3.10). What of it applies here:
- **Model wrapper.** `WhiteboxModel` takes an encoder–decoder model, so the ByT5 reading model fits once the LoRA weights are merged.
- **Estimators that work on discrete strings** (no NLI model, no instruction model): `MaximumSequenceProbability`, `Perplexity`,
  `MeanTokenEntropy`, `MonteCarloSequenceEntropy`, `MonteCarloNormalizedSequenceEntropy`, `LexicalSimilarity` (the sampling
  disagreement of §6.1), `NumSemSets` / `DegMat` / `Eccentricity` / `EigValLaplacian` with lexical similarity in place of entailment,
  `CoCoA`, `MahalanobisDistance` / `RelativeMahalanobisDistance` / `RDE` (fitted on the development pool's hidden states).
  Not used: `PTrue`, the verbalised estimators and `SemanticEntropy` with an NLI model (readings are not sentences to entail).
- **Uncertainty metrics** from `ue_metrics`: `PredictionRejectionArea` (PRR), `RiskCoverageCurveAUC`, `ROCAUC`, `PRAUC`, `ECE`,
  `IsotonicPCC`, Spearman and Kendall.
- **Our generation metrics**, as subclasses of `GenerationMetric`: verdict correct (0 / 1), 1 − CER, 1 − metrical edit distance
  (§4.1). These define the correctness event that PRR ranks against.
- The CRF, lexicon and engine scores of §6.1 are computed by our harness and fed to the same `ue_metrics`, so every source is
  ranked and calibrated by one code path.

## 7. The hosted LLM baseline, when the key arrives
No change to its separation: no owner lexicon, no few-shot example from test, raw line in and reading out. Additions:
- tokens per letter and the share of letters hidden inside multi-letter tokens, per tokenizer (items 51–53); the hypothesis that the
  LLM's error rate rises with that share, tested with a bootstrap interval (item 52);
- the blank-input prior and the planted-claim test (a wrong meter name or a wrong "this line is sound" in the prompt) (items 29, 30);
- strict output schema, format compliance scored apart from correctness, finish reason and refusals checked (items 18, 62);
- cache keyed by a hash of prompt, model and schema, written atomically (item 63); greedy decoding, settings recorded (item 92);
- constrained scoring of candidate labels from log-probabilities where the provider returns them (items 23, 28);
- the delta from adding the meter name or the whole poem to the prompt, measured not assumed (item 59).

## 8. Invariance and behavioural tests
- Orthographic variants of one line (spelling variants, with and without tashkeel) must give the same letter states: consistency
  rate (item 20).
- Shuffling the order of verse lines must not change per-line letter states and must change the rhyme check (item 88): a unit test.
- Letter order survives in the character model (item 54): a unit test.

## 9. Predict before you run (item 58)
Every model experiment has a row in `docs/experiments/MODEL_EXPERIMENT_LOG.md` with the expected result written before the run and the
outcome written after it. The log also records how often the prediction was right.

## 10. Parked (December or later)
Per-layer probes of an Arabic sub-word encoder for letter states (item 46); integrated gradients per letter as the evidence display
(item 44); influence functions for the gold audit (item 47); CKA between base and fine-tuned ByT5 (item 48); the retrieval-glossing
tests for DS02 (items 82–87); topic tags (item 15). Not pursued: preference training (item 26) and anything that needs generated
verse; masked infilling (item 97); agreement statistics (item 61).

## 11. Implementation (plan item 5, after the re-freeze)
- `pipeline/eval/folds.py`: writes `folds.csv` once; asserts of §1.
- `pipeline/eval/reading_models.py`: `--fold k --seed s`, early stopping, out-of-fold prediction files.
- `pipeline/eval/uq.py`: the scores of §6.1, PRR, rejection curves, isotonic calibration, Brier, reliability diagram, abstention.
- `pipeline/eval/make_report.py`: seed spread, CI labels, collapse guard, length buckets, cost column.
- `make eval`: folds × seeds for the chosen configuration, the seeded learning curve, the UQ report; `make eval-quick` unchanged.
- Tests: fold disjointness, the invariance tests of §8.
- Machine time: about 15 ByT5 runs for the chosen configuration plus 9 for the learning curve and 3 for the final model; one run's
  time is recorded in `results/reading_models.md`.

## 12. Methodology per task (11 Nov 2026)
One row per task: what goes in and out, the method, the data it is scored on, the baselines, the metrics (§4.1), where the result is and which experiment-log row holds the prediction. Every learned model uses the folds and seeds of §1–2 and reports the uncertainty of §6. Nothing here reads the test split.

| Task | Input → output | Method | Scored on | Baselines | Metrics | Results, log row |
|---|---|---|---|---|---|---|
| O1a segmentation by layout | extracted text → hemistichs and bayts | rules: breaks, runs of 3+ spaces, pairing of short transcript lines, a cut after half the words of a long line | train + val (WindowDiff 0.0007); test once | none (rule set); wrong documents listed | WindowDiff, Pk, hemistich boundary F1 | `results/segmentation.md`, M4 |
| O1b segmentation by the meter | a paragraph (reading words, no breaks) → hemistich and bayt boundaries | scan every run of words, edit distance to the nearest form of any baḥr (no single baḥr chosen), dynamic programming; a second pass adds the rhyme letter of the second hemistichs and equal size of the two hemistichs; no model | 29 development poems, owner reading and out-of-fold ByT5 reading | a cut every K words | hemistich boundary F1 (exact word and ±1), WindowDiff, bayt F1 | `results/segmentation_paragraph.md`, M5 |
| O2 normaliser | spelling variants → clusters | rules and the owner's variant lists | the owner's variant clusters | identity | B-cubed F1, rhyme false-alarm delta | planned |
| O3a reading | printed hemistich → reading | ByT5-base + LoRA r16, early stopping on the held-out fold; 5 folds × 3 seeds; learning curve 100 / 200 / 300 / all | 632 development lines out-of-fold | lexicon lookup; the printed text | tolerant letter error, mark error (vowel type free, missed sukun costs most), sukun recall, metrical edit distance, tolerant metrical distance (to the poem's class), rhyme sound (line end with its vowels), CER as scored, exact | `results/folds_byt5.md`, `results/vowel_licences.md`, `results/metrics_guide.md`, M1, M2 |
| O3b letter states | printed line → state per letter | feature CRF (sklearn-crfsuite), 5 folds | 632 development lines | most frequent state per letter | per-letter accuracy, macro-F1, line-exact | `results/folds_byt5.md` |
| O3c verdict | predicted reading → sound / break per line | the rule-based scanner against the poem's class reference; no model | 632 development lines | always "sound" | MCC, balanced accuracy, collapse guard, span IoU | `results/folds_byt5.md`, M1 |
| O3d uncertainty | per-line score u → ranking, calibration, abstention | engine flags, token log-probability, sample disagreement, CoCoA, CRF marginals, lexicon OOV; isotonic calibration cross-fitted by fold | the same predictions | length, random | PRR, risk–coverage AUC, AUROC, Brier, ECE; cross-checked with LM-Polygraph | `results/uq_reading.md`, `results/uq_polygraph_check.md`, M3 |
| O4 rhyme | poem → breach flags | rule-based rawī and radf check; breaches are one swapped last word | 56 madmouma poems, 3 seeds | last printed letter | average precision, false-alarm rate at recall 0.9 | `results/rhyme_breach.md`, M4 |
| O5 search | query hemistich → matches; echo groups | built matchers (wordgram and others) against BM25 over character 4-grams | noised known-item search; 198 echo queries | BM25 | Recall@1 against noise, nDCG@10 | `results/search_matchers.md`, M4 |
| O8 hosted LLM | printed hemistich → reading | zero-shot, few-shot, probe; no owner lexicon | val sample, then the test poems once | the learned models | paired delta with bootstrap interval, format compliance, cost | running 11 Nov 2026 (owner's consent 10 Nov: printed lines may go to the services): Claude Opus / Fable / Sonnet / Haiku and Gemini, zero- and few-shot, 100 validation lines; rows beside ByT5 and Qwen on the same lines in `results/llm_rows.md` (`pipeline/eval/llm_report.py`); OpenAI resumed 12 Nov, Kimi partial (budget); the probe is not run. Cost (12 Nov 2026): tokens and seconds per hemistich measured with `llm_baseline.py --usage N` and saved beside the answers, × list prices of the day, in `results/metrics_guide.md` §2 beside the pronunciation score (weights follow the metric ranking of §1 there) |
| Lexicon (DS02) | book footnotes → term and meaning | taken from the diwans, linked to their poems; approved as such (11 Nov 2026) | not a November focus | none | none this month | parked |
