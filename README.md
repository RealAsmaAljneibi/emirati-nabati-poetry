# Emirati Poetry (الشعر الإماراتي)

An AI critic, prosodic mentor and lexical workbench for Emirati Nabati poetry.

> المنصة ناقد ومرشد، لا تنظم الشعر — **The platform is a critic and a guide. It never
> composes poetry.** See `docs/inputs/Ethical_Framework_for_Nabati_Poetry.docx` (binding —
> it wins over anything else in this repo).

Owner: Asma Aljneibi, MBZUAI Master's in Applied AI (MAAI). Domain expert: Prof. Aidha
Masoud (traditional Nabati poetry expert and educator).

## Phases
- **Phase 1** — MAAI7601 Applied NLP course project, ends late Nov 2026.
- **Phase 2** — MAAI capstone (individual), ends May 2027. Proposal is a mandatory approval
  gate; see `docs/inputs/MAAI_Final_Project_Rules_2026.docx`.
- **Phase 3** — post-graduation production/scale (not started).

## Status
`pipeline/extract_poems.py` is verified working end-to-end against the current layout (see "Running
the extraction script" below). `AGENTS.md`, `.agents/skills/`, and the docs/ skeleton files
are still placeholders — `docs/prompts/Global_Skill_Prompt.docx` is on hold for now, not being run.

Milestones, budgets, and task-level tracking live in
`docs/rights/Emirati_Poetry_Capstone_Tracker.xlsx` (Milestones sheet). `data/processed/`
holds the extraction output (git-ignored). The previous `BK-002` mislabeling of Zayed vol. 2
poems (should be `BK-001`) is fixed in `pipeline/extract_poems.py`; see `RIGHTS.md`.

## Repository layout
```
README.md, RIGHTS.md, Makefile, requirements.txt, .gitignore
AGENTS.md, CLAUDE.md, GEMINI.md    instructions for coding agents
.agents/skills/                    canonical skills folder (.claude/skills links to it)

pipeline/        the data pipeline: run these with `make` (see the Makefile)
  extract_poems.py      books -> DS01 (poems, hemistichs, footnotes, glossary, book + page)
  build_khaleeji.py     Gulf recitations -> originality database
  build_ds04_gharadh.py gharadh labels from the books' section headers
  build_ds03_readings.py, ds03_states.py   DS03 reading gold and letter states
  build_feature_registry.py   interface cards from the needs workbook
  check_counts.py       DS01 poem counts vs the counts file
  build_transcription_queue.py   poems the owner still has to transcribe
  fix_text.py, footnotes.py, manual_review.py, measure_joined.py, khaleeji.py   helpers
src/             backend components A, B, D, E, L, M (one module each, added week by week)
ui/              the Gradio / web interface
tests/           pytest; tests/guardrails/ holds the ethics, rights and naming checks
data/            git-ignored (book text, RIGHTS.md). One folder per dataset number, see data/README.md and the spec sheet "Data guide"
                 (`docs/inputs/Emirati_Poetry_Datasets_Spec3.xlsx`): ds01/ ds03/ ds04/ ds12/ khaleeji/, plus manual/ (your inputs),
                 backup/ (all timestamped copies) and interim/ (caches, logs, old versions)
docs/
  plans/, decisions/, interface/   plan, ADRs, feature registry
  pipeline/      how each pipeline script works
  datasheet_*.md                   one datasheet per dataset
  inputs/, knowledge/, prompts/    reference material
  rights/        rights tracker, permission emails, per-book evidence (git-ignored files)
  diwans/        git-ignored. Book source files, one folder per book ID (BK-001 ... BK-008)
  expert-rulings.md, glossary.md, ai-use-log.md, ip/
```

## Running the extraction script
See `docs/pipeline/extract_poems.md`. `python3 pipeline/extract_poems.py` (or `make extract`) reads
`docs/diwans/BK-xxx/` and writes `data/ds01/DS01_poems.xlsx` — verified working for all
four sources (zayed, mitrif, tannaf, majidi). `pytesseract` is required for the two OCR
sources (tannaf, majidi); install it plus system deps per `docs/pipeline/extract_poems.md` §1 if
missing. Full Tannaf OCR takes ~20–40 min; use `--pages` to test a range first.

## Standing rules (apply everywhere in this repo)
- Never write, invent, complete or paraphrase Nabati verse — not in code, data, tests,
  prompts, docs, or UI strings. Refer to verses as `[بيت: corpus_id]`.
- Never propose inter-annotator agreement, kappa, or a second annotator. QA comes from
  expert gold labels, provenance, adjudication logs, and automated checks.
- Never invent rhythm rules, words, attributions, expert opinions, laws, or policies. Use
  `TODO(expert)` or `TODO(verify)`.
- Within-poem rhythm (الإيقاع) and rhyme (القافية) checks are deterministic. The LLM never decides them.
- All 8 books are cleared for retrieval, training and fine-tuning (non-commercial, confirmed Oct
  2026), no redistribution, with citation of book and page. Books and extracted text must never be committed, pushed, or shared — see
  `RIGHTS.md`.
