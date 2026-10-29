# Datasheet — DS03 reading gold (letter states, pronunciation)

**Status (28 Oct 2026):** workbook created, nothing typed yet.

## What it is
- Whole poems from the DS01 val and test splits (Zayed and Bin Mitrif, `phase1_use`). Each poem is 5–30 abyat.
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
- `data/manual/DS03_readings.xlsx`: the gold. Never overwritten; it is backed up on every `make ds03-states`.
- `data/processed/DS03_readings.jsonl`: rows with `check = ok`.
- `data/processed/DS03_lexicon_candidates.csv`: written→spoken word pairs, for the phonetic lexicon.

## Open
- TODO(expert): the conventions for tanween, آ and dagger alif (sheet `encoding`).
- TODO(expert): the dialect pronunciation rules themselves.
- Update the DS03 sheet in `Emirati_Poetry_Datasets_Spec2.xlsx`. It still says "spread across the 4 books"; the decision is Zayed + Bin Mitrif.
