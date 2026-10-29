# AI tool use log

Feeds the capstone "AI Tool Use Disclosure" appendix (MAAI_Final_Project_Rules_2026.docx §8).
One line per session that produced accepted code, text or analysis: date, tool/model,
purpose, what was accepted, how it was verified.

| Date | Tool / model | Purpose | Accepted output | Verification |
|---|---|---|---|---|
| 2026-09-29 | Claude Code (claude-sonnet-5) | Repo restructure: read the capstone tracker + binding docs, proposed and applied the directory skeleton (docs/, data/, src/, tests/, skills scaffolding) | File moves, empty skeleton files, README.md, RIGHTS.md, .gitignore, requirements.txt, Makefile | Directory tree and file counts reviewed by owner in-session; no code logic or data content was generated or altered |
| 2026-09-29 | Claude Code (claude-sonnet-5) | Moved book source files from data/raw/ into docs/diwans/; updated extract_poems.py's SOURCES paths to match and fixed a pre-existing BK-002→BK-001 citation mislabeling found during the earlier restructure; installed pytesseract | extract_poems.py edits (paths + ref fix), README_extract_poems.md, Makefile, RIGHTS.md, README.md updates | Ran the pipeline against all 4 sources (zayed, mitrif full; tannaf, majidi on small --pages ranges) and confirmed correct output, including the corrected BK-001 citation, before writing this log entry |
| 2026-09-29 | Claude Code (claude-sonnet-5) | Full DS01 extraction run (511 poems); built DS04 gharadh taxonomy + labels from the books' own section headers (no taxonomy invented — see ADR-0001) | build_ds04_gharadh.py, docs/decisions/0001-ds04-gharadh-from-book-sections.md, data/processed/DS04_*.csv (git-ignored), Makefile `gharadh` target | Verified match counts per book (BK-001 224/227 exact, BK-007 126/127 fuzzy, BK-006 48/114 fuzzy — flagged low, BK-005 20/20 by position — flagged unverified) before writing the ADR; gharadh_label_en and the exchange_type/gharadh merge question left TODO(expert), not guessed |
| 2026-10-23 | Claude Code (claude-sonnet-5-5) | Clean-up session (docs/prompts/Session_2026-10-23_Cleanup_and_Corpus_Freeze.md): project .venv; committed the 3 Oct rescoped Spec2 + Nabati_All_Needs; renamed the old DS04 spelling to "gharadh" repo-wide; recorded all 8 books as cleared (Oct 2026); parked DS04; implemented `make check-counts`; added pytest tests; read-only analysis of Zayed/Al-Majidi count gaps and OCR quality | Renames and regenerated DS04 outputs; RIGHTS.md/README/extractor/Spec2 wording; check_counts.py, tests/guardrails/test_naming.py, tests/test_ds01.py. NOT applied: Rights Tracker workbook update (draft only) and any extraction/data change (waiting for owner's OK at the Task 4 gate) | DS04 outputs diffed against the old ones (identical apart from names); case-insensitive search for the old spelling = 0 hits (test_naming.py); check-counts run against current DS01 (fails on BK-001, BK-006, BK-005 as expected); Zayed/Al-Majidi findings checked directly against the docx/DS01 rows; pytest results in the session report |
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
