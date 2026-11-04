# Session prompt — pre-fill the `reading` column with a few-shot model

(Saved 29 Oct 2026 from the owner's message. Status: Step 0 plan awaiting the owner's approval; nothing below Step 0 has been run.)

## Task
Speed up writing the `reading` column in DS01. A model pre-fills each row, copying the owner's conventions from 20 rows she has already marked by hand. The owner reviews every row. Model output is **draft**, never gold. Gold comes only after Bu Nasser's review, logged in `docs/expert-rulings.md`.

AGENTS.md rules apply in full: no verse generation; no meter vocabulary; spell it "gharadh"; no IAA; no synthetic verse in data.

**The model never writes a line of its own.** It only re-writes the given line as it is pronounced, with marks.

## The 20 examples are the standard
The owner's 20 hand-marked rows are deliberate. Every choice in them is intentional. Learn the pattern from them. Do not "correct" them. Do not flag their pronunciation choices as errors. Do not ask the expert about them as doubts. If a script disagrees with the examples, the script is wrong.

## Step 0 — Read, then GATE
1. Read AGENTS.md, the workbook's instructions sheet, the existing aligner script, the DS01 schema, ADR-0002 (split strategy) and any current split assignment.
2. Show a plan before writing any script that touches data. Wait for approval.

## Step 1 — The example set
1. Find the 20 rows marked by hand (owner-marked `reading`, first rows of the Zayed sheet). List them by `corpus_id` and poem id, and wait for confirmation.
2. Split check: all 20 must come from training-split poems. If the split is not frozen yet, record their poem ids in `data/splits/fewshot_example_poems.txt`; the ADR-0002 split must then force those poems into train. Never use a validation or test poem as an example.
3. Run the convention checker (Step 3) on the 20 rows. It must pass all 20. If it flags anything, fix the checker. Only show a flag if it looks like a pure typing slip, for example a letter with no mark at all.

## Step 2 — Conventions file
Create `docs/conventions/reading-marking.md` from the instructions sheet plus these rules (all decided):
1. Write what is pronounced. `reading` contains only pronounced letters, including letters pronounced but not written in the book.
2. Mark every pronounced consonant with fatḥa, ḍamma, kasra, sukūn, or shadda + vowel.
3. Long-vowel letters (ا و ي) are sākin by default. A sukūn on them is optional, both forms are correct (دُوْنْ / خَالِقْ). The encoder treats an unmarked long-vowel letter as sākin. Never flag either form.
4. Waṣl alef: write it only where it is pronounced. Drop it where silent (شَمْسِلْشْرَاْقْ، وُشْتَاق); write it where pronounced, e.g. before a sun-letter lam (ادُّوْلَهْ، ارِّيفْ). Same rule for initial alefs such as اِمْنِلْ، ابْثِمَرْهَا.
5. ى is written ا, as it is pronounced: حَتَّا، عَلَا.
6. Names keep quotation marks: "بُوْخَالِدْ".
7. Spaces follow connected speech. The lam of al- may join the previous word: فَرْحَتِل خِيْرْ.
8. The added -n is written where pronounced: وَقْتِنْ، شِيْخِنْ.
9. Forbidden characters: no tatweel, no hyphens, no Latin, no digits.

## Step 3 — Scripts (after the gate)
- Aligner update: add ى ≡ ا and ignore quotation marks of any kind (" « ») like spaces. A test for each.
- `scripts/check_reading_conventions.py`: flags only a consonant with no mark (long-vowel letters exempt) and forbidden characters. Never judges pronunciation choices. Passes all 20 examples; tests use the 20 as passing fixtures.
- `scripts/prefill_reading.py`:
  - Input: DS01 rows where `reading` is empty, or has letters but no marks.
  - Refuse rows from test-split poems with a hard error (test rows are marked by hand only, so LLM bias does not leak into the gold used for the LLM baseline).
  - Two modes per row: `marks-only` (owner typed the pronounced letters; model adds marks only) and `full` (reading empty; model proposes the pronounced form from `original_text`, following rules 1–9 and the examples).
  - Model configurable; default is Claude Code itself in-session (no new API). Ask before adding any paid API.
  - Prompt: conventions file + the 20 examples (`original_text` → `reading`) + batches of ≤20 rows + "output exactly one reading per input row, same row ids, nothing else".
  - Writes to a new column `reading_suggested`. Never overwrite `reading`.
- Validation on every output row (reject and re-try once, then flag): `marks-only`: letters with marks stripped equal the input letters exactly; `full`: run the aligner against `original_text`, attach the drop/add/change report, flag rows with more changes than the most in any of the 20 examples; run the convention checker; reject any row with more words than its input plus 2, and any extra line (verse-leak guard).
- New columns: `marks_source` (`hand` / `llm-fewshot:<model>` / `llm-fewshot+hand`); `reading_status` (`draft` / `gold`; gold only after Bu Nasser's review).

## Step 4 — Run and measure
1. Pre-fill the next 20 training rows only. Show the result.
2. After the owner corrects them, compute the edit distance between `reading_suggested` and her final `reading`, per row, split into letter edits and mark edits.
3. Save to `results/prefill_edit_rates.csv`.
4. When a correction reveals a pattern the conventions file does not state, propose the new rule and add it once approved.
This is evidence for the "delta vs general-purpose models" section and for whether the pre-fill saves time. If most marks are changed, stop and report back instead of scaling up.

## Step 5 — Log
Append to `docs/ai-use-log.md`: date; tool and model; purpose (pre-filling `reading`); what was accepted; how it was verified (aligner, convention checker, owner review).
