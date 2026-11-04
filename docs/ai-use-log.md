# AI tool use log

Feeds the capstone "AI Tool Use Disclosure" appendix (MAAI_Final_Project_Rules_2026.docx §8).
One line per session that produced accepted code, text or analysis: date, tool/model,
purpose, what was accepted, how it was verified.

| Date | Tool / model | Purpose | Accepted output | Verification |
|---|---|---|---|---|
| 2026-09-29 | Claude Code (claude-sonnet-5) | Repo restructure: read the capstone tracker + binding docs, proposed and applied the directory skeleton (docs/, data/, src/, tests/, skills scaffolding) | File moves, empty skeleton files, README.md, RIGHTS.md, .gitignore, requirements.txt, Makefile | Directory tree and file counts reviewed by owner in-session; no code logic or data content was generated or altered |
| 2026-09-29 | Claude Code (claude-sonnet-5) | Moved book source files from data/raw/ into docs/diwans/; updated extract_poems.py's SOURCES paths to match and fixed a pre-existing BK-002→BK-001 citation mislabeling found during the earlier restructure; installed pytesseract | extract_poems.py edits (paths + ref fix), README_extract_poems.md, Makefile, RIGHTS.md, README.md updates | Ran the pipeline against all 4 sources (zayed, mitrif full; tannaf, majidi on small --pages ranges) and confirmed correct output, including the corrected BK-001 citation, before writing this log entry |
| 2026-09-29 | Claude Code (claude-sonnet-5) | Full DS01 extraction run (511 poems); built DS04 gharadh taxonomy + labels from the books' own section headers (no taxonomy invented — see ADR-0001) | build_ds04_gharadh.py, docs/decisions/0001-ds04-gharadh-from-book-sections.md, data/ds04/DS04_*.csv (git-ignored), Makefile `gharadh` target | Verified match counts per book (BK-001 224/227 exact, BK-007 126/127 fuzzy, BK-006 48/114 fuzzy — flagged low, BK-005 20/20 by position — flagged unverified) before writing the ADR; gharadh_label_en and the exchange_type/gharadh merge question left TODO(expert), not guessed |
| 2026-10-23 | Claude Code (claude-sonnet-5-5) | Clean-up session (docs/archive/sessions/Session_2026-10-23_Cleanup_and_Corpus_Freeze.md): project .venv; committed the 3 Oct rescoped Spec2 + Nabati_All_Needs; renamed the old DS04 spelling to "gharadh" repo-wide; recorded all 8 books as cleared (Oct 2026); parked DS04; implemented `make check-counts`; added pytest tests; read-only analysis of Zayed/Al-Majidi count gaps and OCR quality | Renames and regenerated DS04 outputs; RIGHTS.md/README/extractor/Spec2 wording; check_counts.py, tests/guardrails/test_naming.py, tests/test_ds01.py. NOT applied: Rights Tracker workbook update (draft only) and any extraction/data change (waiting for owner's OK at the Task 4 gate) | DS04 outputs diffed against the old ones (identical apart from names); case-insensitive search for the old spelling = 0 hits (test_naming.py); check-counts run against current DS01 (fails on BK-001, BK-006, BK-005 as expected); Zayed/Al-Majidi findings checked directly against the docx/DS01 rows; pytest results in the session report |
| 2026-10-23 | Claude Code (claude-sonnet-5-5) | Corpus-freeze fixes on the owner's decisions: Zayed headings detected by title→poet-line pattern + split-poem merge; Al-Majidi limited to numbered poems with titles repaired from position and prose trimmed; Tannaf repeats dropped and column split improved (timeboxed); tatweel stripped in new normalised_text only; tracker, hosted-LLM rule and README rhythm/rhyme wording applied | extract_poems.py changes; re-extracted DS01 (ZAY 227, MIT 127, TAN 122, MAJ 22); count_exceptions.csv entries for MAJ and TAN; phase1_use=false for Tannaf | `make check-counts` passes (2 documented exceptions); pytest 13 passed; Zayed titles compared with the counts sheet (no missing, no extra); MAJ titles/pages inspected by hand-readable listing |
| 2026-10-23 | Claude Code (claude-sonnet-5-5) | Joined-word fix and review flags (measure_joined.py, row_text gap restoration for the Bin Mitrif text layer, "possible joined words" review issue); gharadh_synonyms.csv + canonical_gharadh column (غزل pair only, TODO(expert)) | extract_poems.py, measure_joined.py, build_ds04_gharadh.py, docs/knowledge/gharadh_synonyms.csv, tests | Joined-token rate measured before/after on the full DS01 (MIT 0.12% → 0.00%); 1-letter-token rate checked for over-splitting; check-counts and pytest re-run |
| 2026-10-23 | Claude Code (claude-sonnet-5-5) | Final corpus-v1 fixes on the owner's decisions: Al-Majidi editor's prose stripped (flagged where uncertain) and phase1_use=false; MIT-0072 4-column split fixed against the PDF page image; شكوى pair added to gharadh_synonyms.csv; datasheet note; tag corpus-v1 | extract_poems.py, docs/knowledge/gharadh_synonyms.csv, docs/datasheet_DS01.md | MIT-0072 page rendered and compared by eye; Majidi first lines listed per poem; check-counts passed; pytest 15 passed |

## 2026-10-24 — Owner review applied to DS01; OCR repairs
- Tool/model: Claude Code (Sonnet 5.5).
- Purpose: apply Aidha's review of the review sheet (her own transcriptions of 33 poems, 10 drops), remove footnote
  markers and OCR symbol noise, split joined words by vocabulary, build the list of poems still to transcribe.
- Accepted: owner text overrides the extractor (manual_review.py); vocabulary-based splitting of 13+ letter tokens only
  when every piece is a known word (fix_text.py); poem ids stay stable.
- Verified: pytest (owner text appears word for word in DS01; parser and splitter tests), make check-counts, joined-word
  rates re-measured. No verse was written by the model; book pages were not sent to any hosted service.

## 2026-10-25 — Footnotes and glossary for all four extracted books
- Tool/model: Claude Code (Sonnet 5.5).
- Purpose: collect footnote terms/definitions (owner's request) and link them to poems and bayts.
- Accepted: Zayed Word footnotes classified; Bin Mitrif page-foot notes split into term/meaning; Tannaf and
  Al-Majidi notes found by the PDF's own font sizes; Al-Majidi footnote lines removed from the verse.
- Verified: pytest (glossary rows clean, no silent joined words, no reversed digits), spot checks of linked
  bayts, make check-counts. Term/meaning split is automatic and marked TODO(expert). No verse written by the
  model; no book page sent to a hosted service.

## 2026-10-27 — Owner review closed; Khaleeji recited poems compiled; Phase 1 plan
- Tool/model: Claude Code (Opus 5.5).
- Purpose: apply the owner's completed transcription file; close the review list; compile the owner's Nabat-AI
  Khaleeji poems in DS01 shape for the "published before?" check; write the Phase 1 plan.
- Accepted: review sheet replaced by an informational extraction_log; owner files backed up on every extract;
  4 one-column Zayed poems read line by line (no pairing guessed); DSK workbook (lines, not hemistichs);
  cross-source candidate pairs by char-trigram overlap; plan in docs/plans/2026-10-27_phase1_plan.md.
- Verified: pytest (23 passed), make check-counts, DSK counts against the DL stats file (106 poems, 36 poets,
  3,340 clips), the 5 Tannaf recordings found in BK-006. No verse written by the model; nothing sent to a hosted service.

## 2026-10-27 (b) — Emirati recitations into DS01; Khaleeji originality database
- Tool/model: Claude Code (Opus 5.5).
- Purpose: owner's request: Emirati recited poems join DS01; the other Gulf poems form an originality database
  in the same structure (public recordings, PUB-001); file for Bu Nasser with the 4 one-column Zayed poems.
- Accepted: automatic clip→bayt grouping by rhyme ending (khaleeji.py), flagged per poem; recordings of book poems share
  the book poem's group_id; RIGHTS.md public-source section; DSK workbook replaced.
- Verified: pytest, make check-counts, the 5 Tannaf recordings linked to their book poems. No verse written by the
  model; nothing sent to a hosted service.

## 2026-10-28 — Owner's Zayed ruling and Khaleeji transcriptions applied
- Tool/model: Claude Code (Opus 5.5).
- Purpose: apply the owner's answers: the one-column Zayed ruling; 19 recited poems she transcribed; 4 recordings she
  marked as already in DS01 (Tannaf book).
- Accepted: rulings in words are read as rulings, not verse; "موجودة في الداتاست" = duplicate of a book poem (dropped,
  linked); ".." = sadr/ajuz separator; البدع/الرد split into two poems in one group; rhyme-based re-cut only when the
  owner's line breaks are irregular, flagged.
- Verified: pytest (24), make check-counts (a drop-detection regression was caught by check-counts and fixed), every
  owner text equals raw_text. No verse written by the model.

## 2026-10-28 (b) — All footnotes; feature registry for the interface; plan update
- Tool/model: Claude Code (Opus 5.5).
- Purpose: collect every footnote in every supplied book (incl. Zayed vol. 1 and BK-002, footnotes only); dialect
  glosses ('X أي Y') into the glossary; build the interface's segment/feature registry from Nabati_All_Needs2.
- Accepted: 2,425 footnotes; 2 new glossary terms (function-word false positives filtered, BK-002 excluded from the
  glossary as encyclopaedic); needs file copied into docs/inputs with the old spelling of gharadh corrected (6 cells); row 61 marked Phase 1
  as the professor's item 3.
- Verified: pytest (27): footnote counts equal the docx footnote counts; registry covers 7 segments and the 13 Phase 1
  rows; check-counts. No verse written by the model.

## 2026-10-28 (c) — DS03 reading workbook; orthography vs phonetic reading (ADR-0003)
- Tool/model: Claude (Opus 5.5), claude.ai chat with access to the repo folder.
- Purpose: build the DS03 gold workbook in which the owner types the phonetic reading of each hemistich; a script
  that derives Khalīlī letter states and orthography↔reading edits; record the owner's two-layer rule as ADR-0003.
- Accepted: build_ds03_readings.py (val 12 poems / 276 hemistichs, test 23 / 568, Zayed + Bin Mitrif, seed 2026,
  a proposal Bu Nasser may change); ds03_states.py; tests/test_ds03_states.py; ADR-0003; docs/datasheet_DS03.md;
  make ds03-sheet / ds03-states.
- Verified: 14 checks pass (encoding, alignment spans, status, round-trip on a copy of the workbook, no "review"
  sheet); manual_review.load unaffected; no banned vocabulary in the new files. pytest itself could not run in the
  VM (no network); run `make test` on the Mac. No verse written by the model; test inputs are bare letter strings.

## 2026-10-28 (d) — Interface shell and workspace (ui/)
- Tool/model: Claude Code (Sonnet 5.5).
- Purpose: build the interface from the UI build prompt v1.0: registry-driven Home, Segment Needs and Workspace, overlay
  editor, engine adapter with an honest mock, Desert Night / Sand Dunes themes, RTL-first.
- Accepted: 6 segments and 74 tools hand-authored from spec §4.3 (owner's names kept); Arabic UI strings written Arabic
  first and checked against the anti-calque rules of the writing skill; self-hosted fonts; Tailwind 3.4; two label
  changes approved by the owner (Hemistich Pattern Check).
- Verified: vitest 64 tests (banned terms, forbidden affordances, naming, registry counts and the 8 live ids, mock
  honesty, no sample verse, span mapping with diacritics, WCAG AA contrast of both themes); eslint; tsc; vite build.
  Not yet checked by eye in a browser. No verse, dialect word, poet or sample result written by the model.

## 2026-10-28 (e) — frontend-design skill applied to the home screen
- Tool/model: Claude Code (Sonnet 5.5).
- Purpose: vendor Anthropic's frontend-design skill (Apache-2.0, docs/ip/third-party-skills.md) and spend its one
  aesthetic risk on the home hero: the founding line set as a bayt with an opening caesura.
- Accepted: that one change; brief pins palettes, fonts and RTL. review-animations was not available, so no
  skill-based motion review was run; a manual RTL motion fix (skeleton shimmer direction) was made instead.
- Verified: vitest, eslint, tsc, vite build. No verse or sample text added.

## 2026-10-28 (f) — Buckets: UI prompt v2 (74 features, 9 buckets), owner changes, motion review
- Tool/model: Claude Code (Sonnet 5.5).
- Purpose: rebuild the interface around nine user-facing buckets with feature tabs (prompt v2); apply the owner's
  approval changes; vendor the skills listed in docs/ip/third-party-skills.md (frontend-design Apache-2.0,
  review-animations MIT at commit 2d22863, arabic-writing-skill licence unconfirmed).
- Accepted: version-detector (retrieve/duplicates) and transcription-check made phase1, fragment-search opened to s1,
  plain one-line hero, partner-institution name in the IP ledger replaced by neutral wording, motion fixes from the
  review-animations pass (opacity-only skeleton, no hover lift, gated hover, 280 ms highlight ring, reduced motion kept
  gentle).
- Verified: vitest 85 tests (registry counts per bucket and segment, the 10 live ids, §4.2 visibility, banned terms,
  forbidden affordances, naming, institution names in ui/ and docs/, mock honesty, no sample verse, span mapping,
  contrast incl. nine bucket accents); eslint; tsc; vite build. Not checked by eye: the browser extension was not
  connected. No verse, dialect word, poet or sample result written by the model.

## 2026-10-29 — reading conventions, aligner, checker
- Tool/model: Claude Code (Sonnet 5.5).
- Purpose: apply the owner's marking conventions to the encoder and aligner, add a convention checker and the conventions file; wording "meter" → "rhythm" in four files. The few-shot pre-fill of `reading` is planned (docs/prompts/prefill_reading_prompt.md) and has NOT been run: it waits for the owner's train-poem examples.
- Accepted: unmarked ا و ي ى and word-final letters sākin by default, ى matching ا or ي, quotation marks ignored, checker for unmarked consonants and forbidden characters, instructions sheet refreshed in the workbook.
- Verified: pytest (99 tests, bare-letter fixtures only, no verse); the encoder re-run on the 19 typed rows (after the word-final rule: all complete except the one row the checker flags). The owner's readings were not changed. No verse, reading or pronunciation written by the model.

## 2026-10-29 — few-shot pre-fill of `reading` (pilot, 20 train hemistichs)
- Tool/model: Claude Code (Sonnet 5.5), in-session; no API.
- Purpose: pilot the pre-fill on MIT-0035 (train split, 20 hemistichs, new `train` sheet of the DS03 workbook) with the owner's 19 MIT-0016 rows as the examples. Val and test rows were not touched; test rows are refused by the script.
- Accepted: nothing yet. The 20 drafts are in `reading_suggested` (status draft, marks_source llm-fewshot:claude-sonnet-5-5); the owner reviews and types her final `reading`, then `prefill_reading.py sync` and `measure` give the edit rates.
- Verified: input letters unchanged by the validation (word-count guard, single line, convention checker; 0 rejected, 0 warnings); pytest 107 tests with bare-letter fixtures. The pronunciations are the model's draft, not checked against the dialect. If most marks are changed the run stops there.

## 2026-10-30 — DS03 data model: mashṭūr re-split, spec numbering, scanner, sync script
- Tool/model: Claude Code (Sonnet 5.5).
- Purpose: restructure DS01/DS03 for the full pipeline (reading → 2s and 3s → meter → verdict); keep the owner's readings as the editing surface. ADR-0005.
- Accepted (owner): mashṭūr set ZAY-0062/0063/0091/0092 (each line a full bayt); datasets numbered as in Emirati_Poetry_Datasets_Spec3.xlsx (spec updated, sheet "Data guide"); workbook renamed `prosodic_emirati_pronunciation.xlsx`; ruling 1 (the four MIT-0016 lines are kept and re-checked by the owner); old flat export `DS03_readings.jsonl` removed; `DS01_review_annotated.xlsx` kept (live input of `make extract`).
- Built: `pipeline/mashtour.py`, `apply_mashtour.py`, `export_ds01.py`, `build_ds12_segmentation.py`, `ds03_sync.py`; `src/emirati_poetry/scan.py` and `config/meters.py`. Backups of every workbook written are in data/backup/.
- Verified: pytest 197 passed + 4 strict expected failures (guideline examples that do not scan to their printed output, reported to the owner); the owner's columns compared cell by cell before/after the push (12,960 cells, 0 changed). Tests use bare-letter fixtures and read the guideline's examples from the guideline file; no verse written by the model. Not verified: the engine's meters and verdicts are drafts on 19 unconfirmed owner readings and 20 LLM draft readings; qāfiya is not guessed yet.

## 2026-10-30 — owner rulings: scan only my tashkeel; at most two patterns per poem
- Tool/model: Claude Code (Sonnet 5.5).
- Purpose: implement owner Rules 1 and 2 (docs/expert-rulings.md): the scanner works on the owner's `reading` only, and each poem gets pattern A or B, one taf'īlāt division per blueprint, ✓/✗ per line with `departs_at`.
- Built: `src/emirati_poetry/pattern.py` (all valid divisions, pattern choice, departure), `ds03_sync.py` scan/push changes (new line columns tafilat_options, fits_blueprint, departs_at, draft_scan; poems sheet pattern, meter_name, meter_category, parent_bahr, coverage, provisional; `poem_analysis.jsonl`); `meter_guess` column renamed `meter_name`. LLM drafts moved out of the gold columns and the verdicts; a departure is `wazn: unknown` with `review`, not kasr.
- Accepted (owner): the two rules as written. Not yet confirmed by the owner: that an incomplete reading never votes for the pattern (my choice, to keep a missing mark from deciding the poem).
- Verified: pytest 216 passed + 4 strict expected failures (guideline examples that do not scan); the owner's columns compared cell by cell before/after the push (5,184 cells, 0 changed). Results on MIT-0016: pattern B, 5 of 19 lines fit; MIT-0035 has no owner readings, only the LLM drafts (scanned as drafts). Tests use numbers only, no verse.
- Not done: the `nabati-wazn-rhyme-engine` skill named in the request does not exist in this repo or in ~/.claude/skills, so its Gotchas could not be updated.

## 2026-10-30 — spelling corrections of the book text (owner notes in column H)
- Tool/model: Claude Code (Sonnet 5.5).
- Purpose: apply the owner's three missing-letter corrections (MIT-0016_9_S, _11_S, _14_S) in DS01, the DS12 raw_text and the pronunciation workbook, keeping them in a list so `make extract` keeps them.
- Accepted (owner): the corrections as the owner wrote them in owner_note. The new words are my reading of those notes (one inserted letter each); the owner should confirm them.
- Verified: pytest 223 passed + 4 expected failures; DS01 export and DS12 rebuilt. The workbook copy of original_text was NOT written because Excel had the file open (lock file); run `.venv/bin/python pipeline/text_fixes.py` after closing it.

## 2026-10-30 — poem with harakat from Bu Nasser loaded as `reading_expert`
- Tool/model: Claude Code (Sonnet 5.5).
- Purpose: add the 18 lines of ZAY-0039 that Bu Nasser supplied with harakat to the pronunciation workbook, as a hint for the owner's manual work; build the comparison with the owner's reading.
- Built: `pipeline/load_expert_marks.py`, source `expert_marks` and `expert_check` in `ds03_sync.py`. Backup before writing: data/backup/..._before_expert_marks_*.xlsx.
- Accepted (owner): the convention that he marks only doubtful harakat, so his text is partial and not scanned. Not decided: the three spelling differences from DS01; his convention against ruling 1.
- Verified: pytest 225 passed + 4 expected failures; the owner's columns untouched. The Word file's text is not copied into the repo.

## 2026-10-30 — `reading_expert` moved next to `reading`
- Tool/model: Claude Code (Sonnet 5.5). `ds03_sync.place_expert_column` inserts the column directly after `reading` in train, val and test and shifts widths, filter and the validation range; the loader uses it. Backup before: data/backup/..._before_expert_marks_*.xlsx. Owner cells compared before/after: 6,048, 0 changed. pytest 227 passed + 4 expected failures.

## 31 Oct 2026 — load_expert_marks: multi-poem file, add poems to the workbook
Extended `pipeline/load_expert_marks.py` (one table per poem, alignment by similarity, `--check`, adds missing poems to their
split sheet, fixes the `typed`/`ok` formulas that pointed at columns shifted by `reading_expert`). Dry run and a copy of the
workbook verified: 14 poems added, 316 lines in `reading_expert`, 3,456 owner cells unchanged. Tests: `tests/test_load_expert_marks.py`.

## 31 Oct 2026 — DS03 gold allocation, drafts, expert marks copy, duplicate poems
Claude Code (Sonnet 5.5). Added `pipeline/apply_gold_allocation.py` + `config/ds03_gold_allocation.tsv` (adds 5 train poems, writes
`gold_priority`/`typing_order`), `pipeline/expert_marks_to_reading.py` (+ `ds03_sync.is_expert_copy`, test), and
`pipeline/apply_duplicate_drops.py` (4 repeated Tannaf poems removed from DS01; exports, DS12, links rebuilt; tests and
`count_exceptions.csv` updated). Wrote 240 `reading_suggested` drafts for train lines with `prefill_reading.py` (model = Claude
Code in-session; every draft is `draft`, checked by the convention checker, none in `reading`). Updated Spec3 (DS03 and DS01 counts),
ADR-0006, the November plan and the rulings log. Backups in `data/backup/`.

## 31 Oct 2026 — pre-fill, Bu Nasser lines as confirmed expert readings, poet-disjoint slice, Bin Mitrif context check
Claude Code (Sonnet 5.5). Applied the owner's 31 Oct rulings: `prefill_reading.py fill` (train 142, val 118, test 0 cells, model =
Claude Code in-session; 374 hand-typed cells compared with the backup, none changed), `prefilled` column, `ds03_sync.py` and
`ds03_states.py` changes (Bu Nasser lines source `expert`/confirmed with state `u`, unchanged pre-fill stays a draft; fixed a
bug that made val drafts count as confirmed), `pipeline/poet_disjoint_slice.py`. Read every Bin Mitrif context line against DS01
poets and links, added `partner_in_book` and the missing-partner poems and poets, applied the owner's two missing-letter
corrections, merged one poet spelling, moved three non-Emirati poems to the Khaleeji database
(`pipeline/add_book_poems_to_khaleeji.py`), promoted three poet-disjoint test poems to gold. Tests, count exceptions, datasheets,
ADR-0006 updated. The 260 + 118 drafts are LLM output, unconfirmed; nothing from the model is gold. Backups in `data/backup/`.

## 31 Oct 2026 (evening) - style analysis and blind check (Claude Sonnet 5.5, in-session)
- Compared the owner's final train/val readings with the model drafts (232 pre-filled lines, 156 changed) and listed the style rules.
- Blind check: 40 owner lines drafted from the rules alone, then compared. Word-level agreement 64/166 (39%); no line identical. Results in the owner report;
  data/ds03/analysis/blind40_*. No test cell was written. Test pre-fill waits for the owner's go-ahead.
- Applied 13 word-level text fixes from owner notes; synced the workbook; set statuses as the owner ruled; added the shadda split to the training export.
- 31 Oct 2026 (night): lexicon built from 556 confirmed lines; two blind checks (ZAY-0182, MIT-0084); 40 test drafts written by the model (ZAY-0004, MIT-0025) into empty test cells only, status draft.
- 31 Oct 2026 (late): test sheet drafted (534 lines) by the owner-trained lexicon + letter model (no LLM text); 76 train/val drafts set to confirmed on the owner's instruction.
- 1 Nov 2026: poem-level adaptation (MIT-0115) of 21 draft lines by the owner-trained lexicon/letter model; 21 owner-note text fixes + 1 word move applied by script.
- 1 Nov 2026: ZAY-0048 (16 lines): 74 unmarked letters filled by the owner-trained lexicon/letter model; Bu Nasser's marks kept.
- 2 Nov 2026: two letterless bayts deleted (MIT-0119, MIT-0095), 4 more missing-letter fixes applied by script.
- 2 Nov 2026: ZAY-0048_7 forms applied; searched Bu Nasser vs book spelling for missing letters.

## 3 Nov 2026 — Expert Rules v3.2, DS03-v3 engine, re-scan (Claude Sonnet 5.5, in-session)
- Wrote `docs/knowledge/METHODOLOGY.md` (one rule file), the `nabati-wazn-rhyme-engine` skill, ADR-0007 and the 3 Nov rulings; archived the old guides (verse removed).
- New engine `src/emirati_poetry/wazn/` (letter states → Khalīlī string → R1/R2/F1 → asbāb/awtād → baḥr templates → ṣadr/ʿajuz consistency → verdicts, licences, kasr/typo candidates, qāfiya per the BN notes, schema validator). No LLM in the engine.
- The 2s/3s code (`scan.py`, `pattern.py`, `config/meters.py`) moved to `legacy/`; `ds03_sync.py scan` now uses `pipeline/ds03_scan_v3.py`; `push` is retired. `make scan POEM=<id>` and `make rescan-ds03` added.
- `pipeline/rescan_ds03.py` re-scanned all 1,328 owner readings into `data/reports/rescan_2026-11-03/` (owner fields hashed before and after: identical). Previous 2/3 verdicts taken from the backed-up tables (`data/backup/ds03_tables_2s3s_20261103/`).
- BN-notes example verses (pp. 13-14) were transcribed by the model from a page render into `tests/fixtures/bn_notes_examples.jsonl` as DRAFTS (32 rows, `reading` empty); the owner confirms them against the crops. Not gold.
- Evals 1-18 of the skill are covered by `tests/test_wazn_engine.py`.
- 4 Nov 2026 (Claude Fable 5.1, in-session): reading checks against the «ما يُنطق يُكتب» rules (221 places, owner to check); what-if trials T3–T6;
  two-sākin fold moved before the reference and primary-taf'īlāt preference (owner's decision) → rescan_2026-11-04 (431 strict / 779 with licences);
  third reviewer's 102 train lines compared (not imported). Experiment log `docs/experiments/EXPERIMENT_LOG.md`.
- 4 Nov 2026 (afternoon, Claude Fable 5.1): merged 216 owner-accepted readings into the workbook by script (priority anchors > rules > reviewer; backups);
  anchors sheet wired as class reference; learned-rule proposal written (not applied); rescan_2026-11-04 refreshed (436 / 781). Tests 182 passed.
- 4 Nov 2026 (evening, Claude Fable 5.1): learned kasra rule applied to 551 owner-accepted lines by script; rescan 733 / 808; anchors book
  refreshed and pre-filled where the template match is exact; article-lām proposal written (not applied).
- 4 Nov 2026 (night, Claude Fable 5.1): `metre_hints.py` written; 43 approved harakāt proposals applied (tagged metre-guided); rescan 776 / 851;
  zihāf candidate list produced for Bu Nasser.
- 4 Nov 2026 (late, Claude Fable 5.1): zihāf layer implemented from the owner-supplied zihāf rules (video source, lecturer not named); rescan 776 / 851 / 865.
- 4 Nov 2026 (night, Claude Sonnet 5.5): 19 owner edits from the anchors sheet written to the golden workbook; 11 learned candidates proposed (not applied).
- 4 Nov 2026 (late evening, Claude Fable 5.1): junction patterns learned from Asma's anchor edits; 45 lines applied with no-regression check; anchors sheet refreshed.
- 4 Nov 2026 (night, Claude Fable 5.1): round 4 — bayt exclusions config, learn_from_anchors4.py (37 lines), anchors refreshed, ZAY-0006 majority reported.
- 4 Nov 2026 (night, Claude Fable 5.1): `balance_poems.py` written and applied at Asma's instruction (215 lines); rescan 1,041 / 1,180 / 1,230 of 1,326.
- 4 Nov 2026 (night, Claude Fable 5.1): poem balance fields added (engine → tables → export); balance table reported.