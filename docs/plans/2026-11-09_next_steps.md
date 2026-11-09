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
| DS04 gharadh, DS12 segmentation | built; DS04 parked until Dec |
| Interface shell (`ui/`) | exists; which cards call the engine is unchecked |

## Decisions Asma owes before the model work resumes
1. **Freeze the gold again.** The models of 5 Nov were trained and tested on the 5 Nov gold; since then 49 + 5 lines changed (6 and 9 Nov).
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

## Do next, in this order (from the 4 Nov plan; 1–4 of that plan are done)
1. **Rhyme (qāfiya) scoring (≈ 4 h).** The engine exists; build rawī labels on the 58 poems, score breach detection, report on all
   lines and on the clean subset. Needs no key and no expert: start here.
2. **Duplicate and echo search (≈ 4 h).** Run the built matchers on DS05 scripted noisy queries and the 5 recording ↔ book pairs; BM25
   vs n-gram vs MinHash; MRR / Recall@k. DS05 pair labels (variant / echo / shared_formula / unrelated) are for Bu Nasser.
3. **Hosted LLM rows (≈ 1 h once the key is given).** Decision 3 above.
4. **DS02 lexicon, 200 entries (≈ 8 h)** from the diwan footnotes and `data/ds03/tables/DS03_lexicon_candidates.csv`; Bu Nasser
   confirms the term / meaning split.
5. **Interface (week of 18–24 Nov).** Wire each Phase 1 card to its engine; committee side-by-side view; the divided writings with
   separators are the display.
6. **Course report (≈ 6 h).** Datasheets (DS01, DS03 current), tables from `results/`, ablations, error analysis, AI-use log; verify the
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
