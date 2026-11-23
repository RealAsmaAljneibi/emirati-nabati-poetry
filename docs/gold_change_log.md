# Gold change log

One entry per change to the DS03 gold (`prosodic_emirati_pronunciation.xlsx`: readings, `marks_source`, split membership). Agents and scripts never edit the gold on their own (Rule zero); an entry here is written for every change the owner instructs, and for every audit or freeze.

## 2026-11-05
- **Audit and freeze, no gold change.** Clean ("template-untouched") subset defined by the `marks_source` rule and frozen: 541 of 1,328 lines (train 122, val 135, test 284), list in `data/splits/clean_eval_subset.txt`, sha256 and per-poem counts in `docs/plans/gold_audit_2026-11-05.md`. Script: `pipeline/eval/gold_audit.py`.
- The brief's figure of 91 excluded lines does not match the data (787 excluded); see the audit.
- Gold readings, `original_text` and splits: unchanged.

## 2026-11-10
- **Re-freeze at her instruction ("re-freeze the last data we worked on"), no gold change.** Tag `ds03-freeze-2026-11-09` on commit 4595e8a. The gold workbook was last saved on 9 Nov 15:24; nothing after that. SHA-256 of the gold workbook, readings, scans, verdicts, poem labels, folds and the clean subset: `data/splits/freeze_2026-11-09.sha256` (git-ignored with `data/`). The 5 Nov test numbers are "on the 5 Nov gold"; the one test run of the final model is made on this gold.

## 2026-11-10 (evening)
- **Book text (`original_text`) corrected at her instruction ("put the sukun on the lam, not before it, and fix this in my gold data").** In BK-007 the PDF extraction put a word-initial sukun before the word's first letter. 26 rows added to `src/emirati_poetry/config/text_corrections.tsv` (words whose only mark is that sukun, in 26 gold hemistichs of 13 MIT poems) and applied with `pipeline/text_fixes.py` to DS01 and the gold workbook, then `make ds01-export`, `ds03_sync.py pull / scan / export` and `make ds12-segmentation`.
- Readings, statuses and verdicts: unchanged (2,596 readings and 1,326 verdicts compared field by field with the backup). Counts unchanged: 1,065 strict, 1,215 with licences.
- Left for her: 11 gold words with the same sukun that also carry other marks, or are a lone letter (MIT-0017_12_A, MIT-0025_1_S, MIT-0035_7_S, MIT-0035_9_S, MIT-0040_17_A, MIT-0042_14_A, MIT-0079_5_S, MIT-0084_12_S, MIT-0098_4_S, MIT-0106_7_A, MIT-0119_2_A), and 338 more words in DS01 outside the gold.
- `text_fixes.py`: a word that occurs in two lines of one poem is now fixed inside each line's own text in the poem's `raw_text`; a fix whose new word extends the old one (ZAY-0048_7_A, بايساد -> بايسادي) is no longer applied twice. Tests in `tests/test_text_fixes.py`.
- The 9 Nov freeze hashes (`data/splits/freeze_2026-11-09.sha256`) no longer match the gold workbook: `original_text` changed in 26 lines. Backups: `data/backup/ds03_before_sukunfix_*`, `DS01_poems_before_textfix_20261110_202357.xlsx`, `prosodic_emirati_pronunciation_before_textfix_20261110_202358.xlsx`, `ds12_before_sukunfix_*`.
