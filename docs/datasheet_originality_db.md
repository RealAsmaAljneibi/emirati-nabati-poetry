# Datasheet — Khaleeji originality database

**File:** `data/khaleeji/Khaleeji_originality_db.xlsx` (git-ignored, rebuilt by `make khaleeji` after `make extract`)
**Built by:** `pipeline/build_khaleeji.py` and `pipeline/khaleeji.py`, from the owner's Nabat-AI project (Mar 2026), `master_dataset_full.xlsx`.
**Source:** PUB-001, public recordings; no permission needed (owner, 27 Oct 2026). Audio files and DL labels are not used. SADA files are conversational speech and are not read.
**Purpose:** a database to check whether a poem was published before, by the same poet or by another (needs 12, 60, 72, 74). It sits beside DS01. The Emirati recited poems are in DS01, not here.

| | |
|---|---|
| Poems | 86: the 83 recordings (Saudi Arabia 25, Kuwait 17, Oman 14, Qatar 12, Bahrain 10, 5 unknown Gulf; with the 3 book poems Saudi Arabia 26, Kuwait 18, Bahrain 11) and 3 book poems of non-Emirati poets moved from DS01 on 31 Oct 2026 (ZAY-0217 Kuwait, ZAY-0221 Bahrain, TAN-0113 Saudi Arabia; ids kept, source_type book; added by `pipeline/add_book_poems_to_khaleeji.py` after `make khaleeji`) |
| Hemistichs | 2,202 |
| Structure | Same `poems` and `hemistichs` columns as DS01, plus `country` and `poem_date`. Also `extraction_log` and `matches_ds01`. |
| IDs | KHA-xxxx, numbered over all 106 recordings. IDs never collide with the 23 Emirati KHA poems in DS01. |
| phase1_use | false |

## Text
`raw_text` is the whole poem as recited: every `text_corrected` clip with the same `source_poem`, joined in order, one clip per line, unchanged.
The bayts in `hemistichs` are grouped automatically from those clips.
Across the 106 recordings, 44 poems repeat a hemistich or bayt as reciters do. These repeats are kept and noted in `extraction_log`.
About 996 of the 3,340 clips have `text_corrected` identical to the Whisper output, so they may never have been hand-corrected.

## Limits
- **The bayt grouping is automatic, from recitation clips** (see `pipeline/khaleeji.py`).
  - 32 poems are "regular" and 51 "needs check": narration before the poem, or bayts merged into one clip.
  - This is good enough for search, where a match only has to land in the right poem, but not for gold labels.
- **The text is a corrected speech transcription,** so spelling follows the recitation, not a printed book.
- **Poet names come from the DL project** and are not yet aligned with DS01 spellings. `same_poet` compares folded names.

## Matches with DS01 (`matches_ds01`)
There is 1 hemistich match: a short shared opening phrase by a different poet. It is a "shared formula" candidate, not copying (need 82). No other Gulf poem in this set matches the books.
