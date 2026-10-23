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
`extract_poems.py` is verified working end-to-end against the current layout (see "Running
the extraction script" below). `AGENTS.md`, `.agents/skills/`, and the docs/ skeleton files
are still placeholders — `docs/Global_Skill_Prompt.docx` is on hold for now, not being run.

Milestones, budgets, and task-level tracking live in
`docs/rights/Emirati_Poetry_Capstone_Tracker.xlsx` (Milestones sheet). `data/processed/`
holds the extraction output (git-ignored). The previous `BK-002` mislabeling of Zayed vol. 2
poems (should be `BK-001`) is fixed in `extract_poems.py`; see `RIGHTS.md`.

## Repository layout
```
AGENTS.md, CLAUDE.md, GEMINI.md   pending — written by the Global Skill Prompt session
.agents/skills/                    canonical skills folder
.claude/skills -> .agents/skills   symlink for Claude Code
docs/
  inputs/        binding/reference docs for the (currently on-hold) Global Skill Prompt session
  decisions/     ADR template + future ADRs
  diwans/        git-ignored. Book source files, one folder per book ID (BK-001 ... BK-008)
  rights/        rights tracker, permission emails, per-book rights-evidence photos
  knowledge/     Nabati prosody/vocabulary notes, per-book poem counts
  expert-rulings.md, glossary.md, ai-use-log.md
  ip/innovation-ledger.md
  Global_Skill_Prompt.docx
data/            git-ignored — see RIGHTS.md. interim/, processed/ (extraction output)
src/             extraction pipeline package (not yet converted from extract_poems.py)
tests/guardrails/   L1 ethics/rights tests (not yet written)
notebooks/, reports/
extract_poems.py, README_extract_poems.md   extraction script + its own README
requirements.txt, Makefile, RIGHTS.md, .gitignore
```

## Running the extraction script
See `README_extract_poems.md`. `python3 extract_poems.py` (or `make extract`) reads
`docs/diwans/BK-xxx/` and writes `data/processed/DS01_poems.xlsx` — verified working for all
four sources (zayed, mitrif, tannaf, majidi). `pytesseract` is required for the two OCR
sources (tannaf, majidi); install it plus system deps per `README_extract_poems.md` §1 if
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
