# Next steps (9 Nov 2026, after the DS03-v3 close)

Supersedes `2026-11-04_where_next.md`. Milestone: **M1.5 Applied NLP, late Nov 2026** (`docs/rights/Emirati_Poetry_Capstone_Tracker.xlsx`).
Rules that stay: no verse in code or docs, one expert, no agreement statistics, no LLM in the engine, the test split is never looked at
while tuning and its numbers are reported once, every result on all 1,328 lines and on the 525 untouched ones, test with and without
the two weak poems (ZAY-0149, TAN-0045).

## State on 9 Nov 2026
| Item | State |
|---|---|
| DS01 corpus (500 poems), splits, footnotes, originality DB | frozen, `corpus-v1` |
| DS03 gold readings | 1,328 lines, 58 poems; 1,065 strict / 1,215 with licences / 1,238 with deviations of 1,326 (93.4 %); bands 25 / 20 / 11 / 2; 525 untouched by any template |
| DS03 method | closed: METHODOLOGY is the one rule source; deviation layer on as the last tier; separator in both writings for every line; workbook shows the current columns |
| Engine (`src/emirati_poetry/wazn/`) | built and tested (195 tests): string, flags R1/R2/R3/F1, feet, meter library with extended forms, consistency, licences, deviation, kasr, rhyme, division |
| Evaluation harness (`pipeline/eval/`) | built; val numbers in `results/`; test run once (5 Nov gold) |
| Baselines | feature CRF, lexicon, ByT5 + LoRA done; **hosted LLM rows not run** (no key) |
| Error injection, gold validity, gold audit | done (`results/`) |
| Paper outline | `docs/plans/paper_outline.md`; citations unverified |
| Text normalisation, similarity matchers | built, tested; not scored on DS05 |
| DS12 segmentation gold | 500 documents with hemistich and verse-line boundaries, rebuilt from DS01 (`make ds12-segmentation`); **no segmenter in `src/` yet, nothing scored** |
| DS04 gharadh | built; parked until Dec |
| Interface shell (`ui/`) | exists; which cards call the engine is unchecked |

## Coverage on 9 Nov 2026: feet and splits (Asma's question)
Every poem that has a gold reading has feet. No poem without a reading has them: the scan starts from the reading, and the book
spelling alone does not give the pronunciation. Drafting the reading of the other 442 poems is what the reading model is for; a draft
becomes gold only after Asma confirms it.

| Set | Poems | Lines (hemistichs) | Feet |
|---|---|---|---|
| DS01 corpus, train / val / test | 334 / 63 / 103 (500) | 10,064 / 1,700 / 2,820 (14,584) | only where a gold reading exists |
| DS03 gold, train / val / test | 15 / 14 / 29 (58) | 316 / 316 / 694 scanned (1,326; plus the 2 excluded epigraph lines of MIT-0107 = 1,328) | all 58 poems: both class references divided into feet with separators; every scanned line divided |
| of which named | 51 | | 7 custom patterns keep their divided references and are named at a later stage |

The splits are DS01's, by poem, and the DS03 gold follows them (ADR-0006). The two weak poems (ZAY-0149, TAN-0045) sit in test.

## Phase 1 outputs and the labels that score them (from the plan of 4 Nov, D7)
| Output | Label | Where it stands on 9 Nov |
|---|---|---|
| O1 Segmentation | DS12 boundaries (from the extraction) | gold built; segmenter and score to do (item 2 below) |
| O2 Normaliser | spelling-variant pairs | matchers built; pairs not yet confirmed or scored |
| O3 Rhythm | the gold readings and verdicts (DS03) | done: 1,326 lines scored, three fit numbers |
| O3 Pronunciation correction | none in November | records corrections only |
| O4 Rhyme | rawī per poem, swapped-rhyme copies as known breaches | engine built; labels and score to do (item 1 below) |
| O5 Exact, half-line, duplicate search | cut and noised verses, poems in two books | matchers built; DS05 queries to score (item 3 below) |
| O6 Semantic similarity | pairs same / borrowed / not | the main labelling job; for Asma and Bu Nasser, not before Dec |
| O8 LLM comparison | reuses the above | hosted rows not run (decision 3) |

## Decisions Asma owes before the model work resumes
1. **Freeze the gold again. DONE 10 Nov: tag `ds03-freeze-2026-11-09`.** The models of 5 Nov were trained and tested on the 5 Nov gold; since then 49 + 5 lines changed (6 and 9 Nov).
   Recommendation: tag `ds03-freeze-2026-11-09`, re-run `make eval-quick` (val only, cheap) on it, and treat the ByT5 test numbers in
   `results/test_final.md` as "on the 5 Nov gold" unless she wants one new single test run on the final gold (it would be *the* run).
2. **Clean-evaluation subset.** 525 untouched readings (`marks_source` hand / owner-corrected / llm-fewshot / reviewer); the overnight
   brief said 91. Recommendation: adopt 525 as the clean subset and say so in the datasheet (already written that way).
3. **Hosted LLM baseline.** Needs an API key, the model list, and her yes to sending val-sample and test-poem text to a hosted service
   (RIGHTS.md). `pipeline/eval/llm_baseline.py` is ready (`--dry-run` builds 100 prompts, no test line in a prompt). The probe covers
   the 29 test poems, not 50.
4. **The verdict step.** Reading CER is fine (0.13) but verdict accuracy is below "always sound". Options on the table: more training
   lines (the learning curve is still falling), engine-ranked beam decoding (puts the scanner into decoding; needs her ruling), or report
   the reading task and the verdict task separately. Recommendation: report separately for the course report; try engine-ranked decoding
   as an ablation only.
5. **Letter-state labels are silver** (alignment over printed letters). Hand-check a sample or drop letter-state F1 from the headline.

## Status after the overnight run (10–11 Nov, unsupervised; Asma: "implement the plan and everything with metrics and folds … and the seeds with the folds")
Done, with results in `results/`: item 1 rhyme (`rhyme_breach.md`: AP 0.99, 0.8 % false alarms on legitimate lines; baseline on spelling alone AP 0.78); item 2
segmentation (`segmentation.md`: books read back exactly, hand-typed transcripts 0.94 hemistich F1 on train + val; 4 mashtour poems with the
four-space gap inside a line are wrong by design of the layout cue); item 3 search (`search_matchers.md`: BM25 over character 4-grams beats
the built matchers on noised known-item search; the matchers are evidence tools, not retrieval engines); item 5 (a) `folds.py` and `fold_runs.py`, (c) `uq.py`, (f) invariance
tests and the experiment log. Item 5 (b) the fold × seed runs and the seeded learning curve are in `results/folds_byt5.md` and `results/uq_reading.md`
(see the header of each for how many runs had finished). Not done and why: decision 1 (re-freeze) and any single test run of a learned model are
Asma's; item 4 (key and consent); item 6 (Bu Nasser); item 7 (interface; not started); 5 (d)/(e) ablations (silver drafts, ByT5-small, engine-ranked decoding need her ruling).

## Do next, in this order (from the 4 Nov plan; 1–4 of that plan are done; items 2 and 5 added at Asma's request, 9 Nov evening)
1. **Rhyme (qāfiya) scoring (≈ 4 h).** The engine exists; build rawī labels on the 58 poems, make swapped-rhyme copies as known
   breaches, score breach detection, report on all lines and on the clean subset. Needs no key and no expert: start here.
2. **Segmentation (O1) scoring (≈ 3 h).** Build the rule segmenter in `src/emirati_poetry/` (line breaks, the `..` separators, the
   first/second hemistich rhyme pattern, as in the plan of 27 Oct); score verse-line boundary F1 and hemistich exact match against
   DS12 on all 500 documents, per book and for the 5 transcripts. Asma checks a sample of pages (low effort). No key, no expert.
3. **Duplicate and echo search (≈ 4 h).** Run the built matchers on DS05 scripted noisy queries and the 5 recording ↔ book pairs; BM25
   vs n-gram vs MinHash; MRR / Recall@k. DS05 pair labels (variant / echo / shared_formula / unrelated) are for Bu Nasser.
4. **Hosted LLM rows (≈ 1 h once the key is given).** Decision 3 above.
5. **Model work (after decision 1, the re-freeze), under the evaluation protocol of 10 Nov** (`docs/knowledge/EVALUATION_PROTOCOL.md`,
   ADR-0008; Asma: folds and seeds yes, uncertainty quantification included). The models agreed on 31 Oct and run on 5 Nov: feature
   CRF letter-state tagger (it replaced the BiLSTM-CRF of the plan), ByT5 + LoRA reading model on the Fine-Tashkeel base (ByT5-base
   size), lexicon baseline. Work, in order (≈ 10 h of work plus machine time):
   - (a) harness: `folds.py` (5 poem-level folds over the 29 development poems, written once, hygiene asserts), `--fold` / `--seed`
     and early stopping in `reading_models.py`, seed spread and CI labels in the report (≈ 3 h);
   - (b) configuration search on folds (1 seed), chosen configuration 5 folds × 3 seeds, learning curve 100 / 200 / 300 / all with
     3 seeds, final model on all 632 lines with 3 seeds and one test table (machine time: ≈ 27 ByT5 runs);
   - (c) `uq.py`: per-line uncertainty scores (ByT5 token log-probability, 5-sample disagreement, CoCoA, CRF marginals, lexicon OOV,
     classical-vs-neural disagreement, engine flags), prediction–rejection curves and PRR, isotonic calibration with Brier and
     reliability diagram, abstention threshold on the folds, in-domain vs poet-disjoint, one running example by id (≈ 4 h);
   - (d) the silver ablation of the 31 Oct plan: scan-filtered model drafts added to the training lines, never as gold;
   - (e) a ByT5-small run as the size ablation, if Asma wants it (decision 6 of 5 Nov); engine-ranked decoding as an ablation only,
     if she rules for it (decision 4);
   - (f) invariance tests (orthographic variants, verse-line order shuffle, letter order) and the model experiment log with a
     prediction before each run (`docs/experiments/MODEL_EXPERIMENT_LOG.md`);
   - (g) the learning curve says more gold lines is the lever that works: every poem Asma reads in train or val adds its lines to the
     development pool; the 442 poems without a reading are the pool. Folds and seeds add no data; they make the numbers trustworthy.
6. **DS02 lexicon, 200 entries (≈ 8 h). PARKED (10 Nov): not a November focus; entries from the diwans linked to their poems count as approved.** from the diwan footnotes and `data/ds03/tables/DS03_lexicon_candidates.csv`; Bu Nasser
   confirms the term / meaning split.
7. **Interface (week of 18–24 Nov).** Wire each Phase 1 card to its engine; committee side-by-side view; the divided writings with
   separators are the display.
8. **Course report (≈ 6 h).** Datasheets (DS01, DS03 current), tables from `results/`, ablations, error analysis, AI-use log; verify the
   related-work citations of the paper outline before use.

## For Bu Nasser (one sitting)
- The watad shift, مستفعلن ⇄ فاعلاتن inside a foot (146 lines): a licence or a kasr?
- MIT-0063 (الونة النبطي) Q-a to Q-c: `docs/experiments/2026-11-06_MIT-0063_wanna_map.md`.
- The variant name of the three-foot الهجيني (forms 5c / 5d); the label of the extended form of فعولن (`//0/00`).
- v3 §13 questions 1–8; DS05 pair labels.
- (Not for this sitting: the 7 unnamed poems are named at a later stage — Asma, 9 Nov.)

## Owner's backlog (any time, no method change)
- The balance workbook of 9 Nov lists the 111 lines the balancing leaves with the deviation tier off: 78 kasr candidates, 12 holds (her
  reading stands), 19 flagged (R1 10, R2 9, F1 1), 2 whose only fix would break another line. With the deviation tier on, 69 kasr
  candidates and 19 flagged lines remain. Any fix goes through the review sheet and `apply_owner_edits.py`.
- MIT-0107 epigraph bayt: detach it from the DS01 poem text? (her decision; it is excluded from the scan meanwhile).
- Optional: transcribe Tannaf footnotes (OCR gaps).
