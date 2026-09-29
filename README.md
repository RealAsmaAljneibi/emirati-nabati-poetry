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
Structural scaffolding only, set up 2026-09-29. `AGENTS.md`, `.agents/skills/`, and the
docs/ skeleton files are placeholders pending a dedicated agent session run from
`docs/Global_Skill_Prompt.docx`. See that file's own "How to use" section before running it
— it also expects a few inputs not yet in this repo (see below).

Milestones, budgets, and task-level tracking live in
`docs/rights/Emirati_Poetry_Capstone_Tracker.xlsx` (Milestones sheet). Current extraction
progress: `data/processed/DS01_poems_sample.xlsx` has 365 poems (ZAY 225, MIT 127, TAN 13
partial; MAJ not yet run). See `RIGHTS.md` for a known book-ID citation bug in that file.

### Inputs still missing for the Global Skill Prompt session
Per `docs/Global_Skill_Prompt.docx` §2, these are expected under `docs/inputs/` but do not
exist in this repo yet: `MAAI7601_syllabus.pdf`, `Nabati_All_Needs.xlsx`, `segment_map.html`,
`architecture_blueprint.*`. The prompt is tolerant of missing files ("if a file is missing,
say so and continue") but the session will do better work with them present.

## Repository layout
```
AGENTS.md, CLAUDE.md, GEMINI.md   pending — written by the Global Skill Prompt session
.agents/skills/                    canonical skills folder
.claude/skills -> .agents/skills   symlink for Claude Code
docs/
  inputs/        binding/reference docs for the Global Skill Prompt session
  decisions/     ADR template + future ADRs
  rights/        rights tracker, permission emails, per-book rights-evidence photos
  knowledge/     Nabati prosody/vocabulary notes, per-book poem counts
  expert-rulings.md, glossary.md, ai-use-log.md
  ip/innovation-ledger.md
  Global_Skill_Prompt.docx
data/            git-ignored — see RIGHTS.md. raw/ (one folder per book ID), interim/, processed/
src/             extraction pipeline package (Step 2 — not yet converted from extract_poems.py)
tests/guardrails/   L1 ethics/rights tests (not yet written)
notebooks/, reports/
extract_poems.py, README_extract_poems.md   current (pre-Step 2) extraction script + its own README
requirements.txt, Makefile, RIGHTS.md, .gitignore
```

## Running the current extraction script
See `README_extract_poems.md`. Note: it currently expects a flat source folder (e.g.
`diwans/`) with hardcoded filenames; those files now live under `data/raw/BK-xxx/`, so the
script needs a path update before `make extract` will actually run (tracked as a Step 2
TODO in the Makefile).

## Standing rules (apply everywhere in this repo)
- Never write, invent, complete or paraphrase Nabati verse — not in code, data, tests,
  prompts, docs, or UI strings. Refer to verses as `[بيت: corpus_id]`.
- Never propose inter-annotator agreement, kappa, or a second annotator. QA comes from
  expert gold labels, provenance, adjudication logs, and automated checks.
- Never invent meters, words, attributions, expert opinions, laws, or policies. Use
  `TODO(expert)` or `TODO(verify)`.
- Meter scansion is deterministic. The LLM never scans meter.
- Book permissions are RAG-only, non-commercial, no redistribution, with citation of book
  and page. Books and extracted text must never be committed, pushed, or shared — see
  `RIGHTS.md`.
