# Where to continue (4 Nov 2026, after the DS03 freeze)

Milestone: **M1.5 Applied NLP, late Nov 2026** (85 h budget, `docs/rights/Emirati_Poetry_Capstone_Tracker.xlsx`, sheet Milestones).
Rules that stay: no verse in code or docs, one expert, no agreement statistics, no LLM in the engine, test never touched while tuning.

## State
| Item | State |
|---|---|
| DS01 corpus (500 poems), splits, footnotes, glossary, originality DB | frozen, `corpus-v1` |
| DS03 gold readings and v3 scan | **closed**, `ds03-freeze-2026-11-04` (92.8 % fit; bands 23/22/11/2) |
| Engine: Khalīlī string, flags, taf'īlāt, baḥr, zihāf, consistency, qāfiya | built and tested (`src/emirati_poetry/wazn/`) |
| Text normalisation layers, similarity matchers (exact, winnowing, MinHash + Smith-Waterman, word n-grams) | built, tested; not yet scored on DS05 |
| DS04 gharadh, DS12 segmentation | built from the books; DS04 parked until Dec |
| Interface shell | exists (`ui/`); which cards already call the engine has not been checked |

## Do next, in this order
1. **Evaluation harness (≈ 6 h).** One script that scores a reader on val/test against the gold: letter-state accuracy and macro-F1, reading edit distance, verdict agreement, bootstrap intervals, per poet. Report each result on all 1,328 lines and on the 541 untouched ones; test with and without the 2 weak poems. Do this first: every later step plugs into it.
2. **Baselines (≈ 3 h).** (a) rules only (reading supplied, scores the scanner); (b) general LLM zero-/few-shot from the raw line, no access to the owner's lexicon; test lines never used as examples.
3. **Letter-state tagger (≈ 8 h + 6 h optional).** Character BiLSTM-CRF on train, tuned on val, scored once on test. ByT5-small only if a GPU is available. Learning curve at 100/200/300 lines.
4. **Silver labels and error injection (≈ 9 h).** Silver = scan-filtered drafts, used as an ablation only. Error-injection generator fills `data/ds03/tables/injected_errors.jsonl` (empty now) from sound hemistichs, to test the kasr/flag detector.
5. **Rhyme (qāfiya) scoring (≈ 4 h).** The engine exists; build rawī labels on the 58 poems and score breach detection.
6. **Duplicate and echo search (≈ 4 h).** Run the built matchers on DS05 scripted noisy queries and the 5 recording↔book pairs; BM25 vs n-gram vs MinHash; MRR/Recall@k.
7. **DS02 lexicon, 200 entries (≈ 8 h)** from the diwan footnotes and glossary; Bu Nasser confirms the term/meaning split.
8. **Interface (week of 18–24 Nov).** Wire each Phase 1 card to its engine; committee side-by-side view.
9. **Course report (≈ 6 h).** Datasheets (DS01, DS03 done), tables, ablations, error analysis, AI-use log.

## For Bu Nasser (one sitting)
- The watad shift, مستفعلن ⇄ فاعلاتن inside a foot (146 lines): a licence or kasr?
- Names for the 9 poems with no baḥr name (MIT-0042, 0055, 0063, 0090, TAN-0045, ZAY-0034, 0136, 0149, 0198).
- v3 §13 questions 1–8; Q3 names; DS05 pair labels (variant / echo / shared_formula / unrelated).

## Owner's backlog (any time, no method change)
- 57 empty anchor rows and the 95 non-fitting lines: fix in the balance workbook; `make balance` is a dry run, applying is her decision.
- MIT-0107 epigraph bayt: detach it from the DS01 poem text? (her decision)
- Optional: transcribe Tannaf footnotes (OCR gaps).
