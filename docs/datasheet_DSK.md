# Datasheet — DSK Khaleeji recited poems

**File:** `data/processed/DSK_khaleeji_poems.xlsx` (git-ignored, rebuilt by `make khaleeji`)
**Built by:** `build_khaleeji.py`, from the owner's Nabat-AI deep-learning project (Mar 2026),
`data/processed/master_dataset_full.xlsx`. That file is the DL project's authoritative export; the CSV holds the same text.
**Why:** this is a second source for the committee check "has this poem been published before, by the same poet or by another?"
It supports needs 12, 60, 72 and 74 (DS05), and adds Gulf poets who are not in the 8 books.

| | |
|---|---|
| Poems | 106 (Saudi Arabia 25, UAE 23, Kuwait 17, Oman 14, Qatar 12, Bahrain 10, unknown 5) |
| Poets | 36 |
| Lines | 3,340 audio clips, each line read as `text_corrected` |
| Split | `split` = the DS01 hash of group_id: 81 train / 9 val / 16 test. `dl_split` keeps the DL project's poet-disjoint split. |
| phase1_use | false: these poems are not part of the rhythm or rhyme gold set |

## How it differs from DS01
- **Lines are not hemistichs.**
  - A line is one audio clip, cut where the reciter paused. It can be a hemistich, part of one, or a whole bayt.
  - The sheet is named `lines` and does not label sadr or ajuz.
  - Splitting lines into abyat is a segmentation task (DS12) and is not done here.
- **The text is from speech.**
  - Each line has the corrected transcription (`original_text`) and the raw ASR (`asr_text`).
  - Spelling follows the recitation, not a book. For example, «أتشرّق» appears where the book prints «اتْشرّف».
  - These spelling differences make the set useful as realistic, noisy queries for duplicate and variant search.
- **Labels are kept apart.** The DL labels (genre, emotion, value, audio quality, imagery, translation) are in the `labels` sheet. They are AI-silver or single-annotator labels, not gold labels, and Phase 1 does not use them.
- **Not read:** the SADA files (`sada_*.jsonl`), which are conversational speech, not poems.

## Cross-source matches (`dl_vs_ds01`)
The `dl_vs_ds01` sheet lists Khaleeji lines that match a DS01 hemistich or bayt.
- **Method:** character-trigram Jaccard ≥ 0.5 on normalised letters.
- **Result:** 42 lines match.
  - 41 are recordings of Rashid bin Tannaf poems that are also in BK-006. This is the same poet published in two sources:
    - KHA-0034 ↔ TAN-0063
    - KHA-0042 ↔ TAN-0058
    - KHA-0060 ↔ TAN-0030
    - KHA-0083 ↔ TAN-0094
    - KHA-0099 ↔ TAN-0068
  - 1 is a short, shared opening phrase by a different poet: KHA-0037 ↔ TAN-0053, score 0.50. It is a candidate for the "shared formula" label, not plagiarism (need 82).
- **Status:** these are candidates for DS05 pairs. The relation labels (variant / echo / shared_formula / unrelated) are for the expert to assign.

## Known gaps — TODO(owner)
- The source and permission of the recordings are not recorded here. `permission` = "TODO(owner)".
- The country is unknown for 5 poems (`poem_new_01`–`05`).
- `poem_date` is free text as given (e.g. "2010s", "contemporary", "unknown").
- Poet names come from the DL project. They are not yet checked against DS01 spellings, so `same_poet` uses a folded-name comparison.
