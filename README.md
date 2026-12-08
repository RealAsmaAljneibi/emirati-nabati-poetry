# Emirati Poetry (الشعر الإماراتي)

An AI critic, prosodic mentor and lexical workbench for Emirati Nabati poetry.

> المنصة ناقد ومرشد، لا تنظم الشعر — **The platform is a critic and a guide. It never
> composes poetry.** See `docs/inputs/Ethical_Framework_for_Nabati_Poetry.docx` (binding —
> it wins over anything else in this repo).

Owner: Asma Aljneibi, MBZUAI Master's in Applied AI (MAAI). Domain expert: Dr. Aidha
Masoud (traditional Nabati poetry expert and educator).

## Quick start for assessors
Needs Python 3.11+ and Node 20+ (macOS or Linux). The book data is not in this repository (RIGHTS.md); the two zips are in the
assessor folder linked in the report's Deliverables section, shared for assessment only.

**Getting the data from Google Drive** (no Google account or sign-in needed):
1. Open the assessor folder: https://drive.google.com/drive/folders/1WO9ycF57eOl76meivO-r0SmmksHgLHI1
2. It holds two files: `emirati_nabati_datasets_2026-12.zip` (3.9 MB: DS01, DS03 with splits, DS12, datasheets) and
   `emirati_nabati_reading_model_2026-12.zip` (19.7 MB: the LoRA reading model).
3. For each file: click it, then the download arrow (top right), or right-click it in the folder and choose **Download**.
   Keep both zips as they are (do not unzip); they land in `~/Downloads`.
4. If the link asks for access, the folder is "anyone with the link can view"; try a private window or email the owner.
5. Run the setup line below; it places everything under `data/` and downloads the ByT5 base model from Hugging Face.
```
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python pipeline/setup_assessor_data.py ~/Downloads/emirati_nabati_datasets_2026-12.zip ~/Downloads/emirati_nabati_reading_model_2026-12.zip
make test                      # engine tests (data-dependent tests skip when the data is absent)
make serve                     # terminal 1: the local engine on 127.0.0.1:8765 (first start loads the models)
cd ui && npm ci && cd ..       # once
make ui-live                   # terminal 2: open http://localhost:5173
```
The page has three tools (Insert a poem, Poetic scale, Look up a verse) and a **Guide for assessors** at the top: each
"Try an example" button loads a real poem from the local corpus and runs the tool, so nothing needs typing.
Reading corrections confirmed in the Poetic scale are saved to `data/feedback/` and used by `make train-with-corrections`.

## Phases
- **Phase 1** — MAAI7601 Applied NLP course project, ends late Nov 2026.
- **Phase 2** — MAAI capstone (individual), ends May 2027. Proposal is a mandatory approval
  gate; see `docs/inputs/MAAI_Final_Project_Rules_2026.docx`.
- **Phase 3** — post-graduation production/scale (not started).

## Status (4 Nov 2026)
- **Data:** DS01 corpus frozen (`corpus-v1`). **DS03 data collection is closed** (tag `ds03-freeze-2026-11-04`): 58 poems, 1,328 confirmed
  readings, 1,238 of 1,326 scanned lines fit a template (93.4 %; 1,065 strict, 1,215 with licences), each poem carries its balance band. See `docs/datasheet_DS03.md`.
- **Engine:** `src/emirati_poetry/wazn/` (Expert Rules v3: Khalīlī string, R1/R2/F1, asbāb/awtād, taf'īlāt, baḥr templates, zihāf, qāfiya),
  no LLM. `src/emirati_poetry/normalise/` and `similarity/` are built and tested.
- **Interface on the engine:** `make serve` (local engine server, `pipeline/serve_engine.py`) and `make ui-live` (the `ui/` interface on it).
- **Course methods applied:** `docs/course_methods_applied.md` (Applied NLP lab methods by item number, linked to code and results).
- **Next:** see `docs/plans/2026-11-09_next_steps.md` (supersedes the 4 Nov plan). Milestones and hours: `docs/rights/Emirati_Poetry_Capstone_Tracker.xlsx`.

## Repository layout
```
README.md, RIGHTS.md, AGENTS.md (CLAUDE.md and GEMINI.md point to it), Makefile, requirements.txt
.agents/skills/    canonical skills folder (.claude/skills links to it)
src/emirati_poetry/  the engine: wazn/ (scan, zihāf, qāfiya), normalise/, similarity/, config/
pipeline/          data steps, run with `make`; see pipeline/README.md
tests/             pytest; tests/guardrails/ holds the ethics, rights and naming checks; tests/fixtures/ the expert's example fixtures
ui/                the web interface (feature cards from docs/interface/feature_registry.json)
data/              git-ignored; one folder per dataset (ds01 ds03 ds04 ds12 khaleeji) plus manual/ backup/ interim/ reports/; see data/README.md
docs/
  knowledge/       METHODOLOGY.md (every rule), EVALUATION_PROTOCOL.md (folds, seeds, intervals, uncertainty), the expert's notes (BN_NOTES), Expert Rules v3, the zihāf rules
  expert-rulings.md, decisions/ (ADRs), experiments/ (EXPERIMENT_LOG, MODEL_EXPERIMENT_LOG), conventions/   the dated log and the choices behind the method
  datasheet_*.md   one datasheet per dataset
  plans/           phase plan, November model plan, overnight log, next_steps (the live one is the latest date)
  inputs/, interface/, pipeline/, ip/, ai-use-log.md   reference, generated interface registry, script notes, IP ledger (the glossary is METHODOLOGY §2)
  archive/         superseded guides and session prompts (history only)
  rights/, diwans/, aidha_masoud/, papers/   rights evidence, book sources, expert PDF, third-party papers: git-ignored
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
