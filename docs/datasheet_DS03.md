# Datasheet — DS03 reading gold (letter states, pronunciation)

**Status (31 Oct 2026):** workbook holds 1,330 lines (train 316, val 316, test 698); 962 are gold targets (train 316, val 194, test 452), see ADR-0006 and `config/ds03_gold_allocation.tsv`. Bu Nasser's marks are in `reading` (`marks_source = bu-nasser-marks`); train drafts are in `reading_suggested`.

## What it is
- Whole poems from all three DS01 splits (Zayed and Bin Mitrif, `phase1_use`; plus 5 Bin Tannaf poems in train as noisy-OCR training text, owner decision 31 Oct 2026). Each poem is 5–30 abyat. Train gold ≈300, val ≈200, test ≈450 hemistichs: a rules checker needs val/test to be scored, a trained letter-state tagger needs train gold (reasons in ADR-0006).
- One row per hemistich.
- The owner types the phonetic `reading` (ADR-0003).
- `pipeline/ds03_states.py` derives:
  - `states`: Khalīlī 1/0 letter states;
  - `check`;
  - `edits`: spans in `original_text`.

## Selection (proposal)
- **Seed:** 2026.
- **val:** 12 poems (7 Zayed, 5 Bin Mitrif), 276 hemistichs.
- **test:** 23 poems (12 Zayed, 11 Bin Mitrif), 568 hemistichs.
- Bu Nasser may swap poems. Rebuild with `--poems` before any typing.
- Poems flagged in `manual_review.EXTRA_FLAGS` are excluded.

## Provenance and quality
- **Source of the text:** DS01 (`poem_id` → book and page).
- **Source of the reading:** the owner. Rows marked `disputed` are ruled on by Bu Nasser, and each ruling is logged in `docs/expert-rulings.md`.
- **Quality comes from:**
  - the expert's rulings;
  - the automatic `check` (every pronounced letter marked);
  - the alignment edits, reviewed per poem.
- No agreement statistics.

## Files (git-ignored)
- `data/ds03/owner/prosodic_emirati_pronunciation.xlsx`: the gold. Never overwritten; it is backed up on every `make ds03-states`.
- (the old flat export `DS03_readings.jsonl` was removed 30 Oct 2026: the DS03 tables are in `data/ds03/`, see the spec sheet "Data guide")
- `data/ds03/tables/DS03_lexicon_candidates.csv`: written→spoken word pairs, for the phonetic lexicon.

## Open
- TODO(expert): the conventions for tanween, آ and dagger alif (sheet `encoding`).
- TODO(expert): the dialect pronunciation rules themselves.
- Update the DS03 sheet in `Emirati_Poetry_Datasets_Spec2.xlsx`. It still says "spread across the 4 books"; the decision is Zayed + Bin Mitrif.


## How the test gold readings were produced (31 Oct 2026)

The test gold readings are produced by the owner **correcting model drafts**, not by typing from scratch. Drafts: word lexicon from the owner's confirmed train/val readings (`pipeline/ds03_lexicon.py`) first, then Claude Sonnet 5.5 with the owner's most similar lines, rules as fallback; the source of every word is recorded (data/ds03/lexicon/sources_*.csv). Drafts stay `draft` until the owner changes or confirms them; Bu Nasser's 124 test lines are untouched. Because the drafts anchor the owner, any LLM baseline reported in evaluation must be run separately, with no access to the owner's lexicon or examples. Blind check on two held-out val poems: word agreement 33% and 41% (see docs/expert-rulings.md).
