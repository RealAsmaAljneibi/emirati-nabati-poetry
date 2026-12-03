# AGENTS.md — Emirati Nabati poetry datasets (Phase 1, MAAI7601)

Read `docs/knowledge/METHODOLOGY.md`: the one place for every rule. `docs/expert-rulings.md` is the dated log and wins on conflict.
`EXPERT_RULES_v3.md` and the BN notes are references; `docs/archive/` holds old guides (history only). Cite the rule set as "Expert Rules"; never name the video lecturer.
Bu Nasser (Dr. Aidha Masoud) is the project's expert and may be named; a second Emirati poetry expert does spot audits as an independent check (a third eye, not a source of rules).

## Terms (readable by a non-Arabic speaker)
One English term per concept, from the glossary in METHODOLOGY §2: meter (= baḥr; the two are one word), foot (= taf'īlah), hemistich
(shaṭr), first / second hemistich (ṣadr / ʿajuz), verse line (bayt), moving / still letter, sound (سليم), break (kasr), deviation (zihāf),
licence, class reference, separator. Use the English word in prose, reports, comments and chat; the Arabic may follow it once in brackets.
Spell it "meter". Every reading she edits comes back through `pipeline/apply_owner_edits.py` (sheet, column, tag), never by hand in code.

## Binding domain rule
The scan order, the hard checks (R1, R2, R3, F1: flags, never edits), the units, taf'īlāt and baḥr library, the per-class consistency,
the licences, the fold and the disputed zihāf layer are stated once, in METHODOLOGY §4–§11 (rule index by date in §0). Do not restate
them here or in any other file; a new ruling is logged in `docs/expert-rulings.md` and written into its METHODOLOGY section.

## Reading the expert's notes
Read `docs/knowledge/BN_NOTES_2026-11_nabati_wazn.md`, not the PDF. Open the PDF (path in RIGHTS.md) only once, for Step 3b: transcribing the example verses on pp. 13-14 into the fixtures.

## Rule zero
Owner-written or owner-confirmed fields (above all `reading`, `emirati_vocalized`, tashkeel) are read-only for every agent, script and model.
Output goes to new files. Compare readings only after Unicode normalisation. `original_text` changes only through
`pipeline/text_fixes.py` and `src/emirati_poetry/config/text_corrections.tsv`.

## Standing rules
- No Nabati verse in code, tests, docs or examples; refer to a line by id («[بيت: corpus_id]»). Strings of `/` and `0` are not verse.
  The only exception is the example verses of the expert's notes (BN-NOTES-2026-11, RIGHTS.md), as fixtures under `tests/fixtures/`.
- Emirati Nabati only. No Fuṣḥā meters or taf'īlāt logic.
- Never delete a poem. Emirati poets only (others go to the Khaleeji DB).
- Back up to `data/backup/` before writing a data file. `data/` is git-ignored; never commit book or extracted text (RIGHTS.md).
- Excel is the owner's editing surface; refuse to write if the lock file `~$<name>.xlsx` exists.
- Model drafts are never gold. The LLM baseline runs separately with no access to the owner's lexicon. The datasheet says that test gold
  was produced by correcting drafts.
- Hand transcription has priority: never overwrite or "fix" the owner's reading; list disagreements instead.
- Write "gharadh". No inter-annotator agreement or kappa. No external institution names. Do not decide open capstone questions.
- The engine uses no LLM. Use `.venv/bin/python`.
- Commit only when asked.

## Resolved (3 Nov 2026)
- al-Ṭarooq (الطاروق) and shadd / qafl / qāriʿa: defined in the expert's notes (v3 §2).

## Still open for the expert
v3 §13 (questions 1–8). Each carries a TODO(expert) in the rules; do not guess.

## Where things are
- `src/emirati_poetry/` engine and config; `pipeline/` data steps; `tests/` (incl. `tests/guardrails/`).
- `docs/decisions/` ADRs (method change: ADR-0007); `docs/conventions/reading-marking.md` (owner's reading marks and general patterns).
