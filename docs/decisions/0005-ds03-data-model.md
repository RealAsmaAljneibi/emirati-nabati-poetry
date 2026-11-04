# ADR-0005: DS03 data model — reading → 2s and 3s → meter → verdict, numbered as in the dataset spec

Date: 2026-10-30
Status: Accepted (owner rulings of 30 Oct 2026); engine meters and verdicts are drafts until the owner / expert confirm

## Context
DS03 turns an owner-typed phonetic reading into letter states, the 2s and 3s, taf'īlāt, the poem's meter and a verdict
per line. The system is the whole pipeline (raw text → abyat → ṣadr/ʿajuz or a mashṭūr line → reading → 2s and 3s →
meter → verdict with character spans); error injection is one evaluation slice. Laḥn (melody) is not judged. The prosody
source of truth is the Expert Rules (`docs/knowledge/NABATI_METERS_GUIDELINE.md`); newer guidelines win over older ones.

## Decisions
1. **Numbering.** Every table is filed under its dataset number and uses the file and column names of
   `Emirati_Poetry_Datasets_Spec3.xlsx` (copy: `docs/inputs/`, sheet "Data guide"): DS01 `data/ds01/` (poems,
   hemistichs, id_map), DS03 `data/ds03/` (readings, scans, verdicts, letters, hemistich_labels, poem_labels.csv,
   injected_errors), DS12 `data/ds12/segmentation.jsonl`. Additions to the spec are marked as such there.
2. **Mashṭūr.** ZAY-0062, 0063, 0091 and 0092 (the Taghrūdah) are mashṭūr: each printed line is a full bayt, position
   `mashtour`, id `{poem}_{n}_M`. This replaces the 27 Oct pairing of their lines into ṣadr/ʿajuz (the stale ruling still
   sits in the owner's review sheet and is overridden in `extract_poems.py`). 26 lines; 30 ids in `id_map.jsonl`.
3. **The owner's readings are never altered.** The workbook (renamed `prosodic_emirati_pronunciation.xlsx`) stays the
   editing surface; `reading` is the owner's column. Every reading is an unconfirmed draft (ruling 3): none is gold, none is
   "fixed", no line is dropped for failing to scan. Several readings per hemistich are allowed; precedence: expert
   confirmed > owner confirmed > expert draft > owner draft > llm_draft > model.
4. **Ruling 1.** A letter without a mark is not pronounced and is dropped (as in the guideline's reference scanner) and is
   recorded in `dropped_letters`; madd letters ا و ي ى after a short vowel stay madd. The four readings with unmarked
   word-final letters (MIT-0016_1_S, _2_S, _2_A, _3_S) are not dropped: the owner will re-check them
   (`config/owner_recheck_lines.txt`; the scan keeps the letter as sākin and flags `owner_recheck`). README rule 12 of the
   workbook is rewritten accordingly. Still to align: `ds03_states.py` and the `encoding` sheet encode "last letter
   unmarked = sākin" (owner, 29 Oct), which the scan no longer follows.
5. **Verdicts.** `wazn` is `salim` or `kasr` only for a complete reading that is not flagged; a reading with a missing mark
   or an owner re-check gets `unknown` and does not vote on the poem's blueprint. `qafiya` is `unknown`: the engine does not
   yet guess the rawī (needs the expert's definition for the dialect).
6. **Where the guideline does not reproduce.** The scanner follows the guideline; examples that do not scan to the printed
   output are reported, not fitted: guideline 4.1 item 1 (the example input leaves word-final letters unmarked, so the printed
   2-2-3-2 needs letters the reference scanner drops), item 4 (two longer forms of the pronoun particles scan to one 3, the
   guideline prints 2-2) and one phrase in item 6 with a single result for a group of forms. They are strict expected failures in `tests/test_scan.py`.
7. **Exchange links.** Links (initiates / replies / mujarah / follow-up, thread, addressee) stay in
   `data/ds01/DS01_dialogue_links.csv` (DS01) and travel with the poem in `exports/poems_master.jsonl`; `poem_labels.csv`
   compares a reply's or mujarah's blueprint with the poem it answers (`blueprint_matches_linked`, informational).
8. **Training export.** `train_seq2seq.jsonl` takes confirmed readings only: input is the raw line and its raw
   neighbours, target is the reading; no blueprint, meter, locks or sub_dialect in the input (they would teach the model to
   pick readings that scan and hide real kasr).

9. **Rules 1 and 2 (owner, 30 Oct 2026, later the same day).** Only the owner's `reading` is scanned into the gold columns
   (LLM drafts go to `draft_scan` / `basis: draft_llm`). Each poem has at most two patterns (A, or B = one ṣadr and one ʿajuz
   sequence; mashṭūr one); the division of taf'īlāt is chosen per poem. A line off its pattern is ✗ with `departs_at` and
   `wazn: unknown`, not kasr, until the owner reviews it (this supersedes the engine kasr of decision 5). See
   `docs/expert-rulings.md` and `src/emirati_poetry/pattern.py`.

## Consequences
`ds03_sync.py {pull,scan,push,export}` is the only bridge between the workbook and the tables; derived tables can be deleted
and rebuilt. `data/` is git-ignored (RIGHTS.md): the tables are not committed, readings are backed up before each pull.

> **Note (3 Nov 2026):** the 2s/3s layer and Pattern A/B mentioned above were dropped by ADR-0007 (`0007-khalili-asbab-template-scanning.md`). This record is kept as history.
