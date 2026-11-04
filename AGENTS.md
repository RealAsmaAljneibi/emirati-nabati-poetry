# AGENTS.md — Emirati Nabati poetry datasets (Phase 1, MAAI7601)

Read `docs/knowledge/METHODOLOGY.md`: the one place for every rule. `docs/expert-rulings.md` is the dated log and wins on conflict.
`EXPERT_RULES_v3.md` and the BN notes are references; `docs/archive/` holds old guides (history only). Cite the rule set as "Expert Rules"; never name the video lecturer.
Bu Nasser is the project's one expert and may be named.

## Binding domain rule (3 Nov 2026)
Scan in this order and no other: letter states → the Khalīlī `/` `0` string → hard checks R1 (at most two moving letters in a row),
R2 (two sākins meet only at the end of a word or the end of a shaṭr) and F1 (shaṭr ends on a moving letter) → asbāb and awtād of the
expert's notes (v3 §6) → baḥr templates (v3 §7–8). Consistency is ṣadr with the poem's ṣadrs and ʿajuz with its ʿajuz (a mashṭūr poem is one
class). R1/R2/F1 are flags for the owner, never edits. There are no 2s and 3s, no divider rules, no group exclusivity and no Pattern A/B.
The labels مفاعي and مستف are removed (use فعولن and فاعل). Shared templates are told apart by rhyme structure and bayt form (v3 §8.3).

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
- Write "gharadh". No inter-annotator agreement or kappa. One expert. No external institution names. Do not decide open capstone questions.
- The engine uses no LLM. Use `.venv/bin/python`.
- Commit only when asked.

## Resolved (3 Nov 2026)
- al-Ṭarooq (الطاروق) and shadd / qafl / qāriʿa: defined in the expert's notes (v3 §2).

## Still open for the expert
v3 §13 (questions 1–8). Each carries a TODO(expert) in the rules; do not guess.

## Where things are
- `src/emirati_poetry/` engine and config; `pipeline/` data steps; `tests/` (incl. `tests/guardrails/`).
- `docs/decisions/` ADRs (method change: ADR-0007); `docs/conventions/reading-marking.md` (owner's reading marks and general patterns).
