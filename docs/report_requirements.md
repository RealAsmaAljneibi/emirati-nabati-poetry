# Report requirements and evidence map

Reference for the written report on the Emirati Nabati work: what the document must contain, how it is formatted and judged, and
where each point is backed in the repository. Source: the course's final report brief, transcribed 18 Nov 2026. The report is an
individual piece of work worth 40 % of the course mark. The deadline is not yet announced.

## 1. Deliverable

| item | requirement |
|---|---|
| file | one PDF, at most 100 MB, holding the report and any appendices |
| repository | clickable GitHub URL and the exact commit hash, both in section 2 (Deliverables); the repository must be readable by the assessors |
| code state | the code and experiment scripts at that commit match the report |
| links | data and models needed to assess the work; no passwords or API keys |
| length | main report at most 4 pages, abstract and conclusion included; references and appendices are outside the limit |
| appendices | optional: extra diagrams, detailed results, examples; essential explanations and main results stay in the main report; long code and logs stay in the repository |
| generative AI | allowed; every statement in the report must be explainable by the author |

## 2. Structure (this order)

Title and author name at the top of page 1, then an unnumbered **Abstract** (problem, solution, main results). No cover page.

| no. | section | content |
|---|---|---|
| 1 | Motivation and objectives | the NLP problem, intended users, practical or scientific value, objectives |
| 2 | Deliverables | repository URL, exact commit, models, datasets, other outputs |
| 3 | Methods and implementation | data sources and preparation, methods and models, reasons for the main choices, how they were applied, significant changes from the proposal |
| 4 | Evaluation and results | evaluation data and methods, metrics, main results, baselines or comparisons, interpretation, error analysis; justification of the evaluation and training data (relevance, quality, coverage, size, separation to avoid leakage) |
| 5 | Conclusion | what was achieved, main findings |
| | References (optional, encouraged) | bibliographic details of every cited source |

## 3. Formatting

| element | format |
|---|---|
| page | A4, single column, 2.5 cm margins on all sides |
| body text and abstract | Times New Roman 12 pt, justified |
| line spacing | 1.15 |
| paragraph spacing | 0 pt before, 6 pt after; no first-line indent, no extra blank lines |
| title | 16 pt, bold, centred |
| author name | 12 pt, centred, below the title |
| main section headings | 14 pt, bold, left-aligned |
| subsection headings | 12 pt, bold, left-aligned |
| spacing around headings | 12 pt before, 6 pt after |
| tables and figure captions | Times New Roman, at least 10 pt, single-spaced |
| code snippets | monospace, at least 10 pt, single-spaced |
| page numbers | bottom right |
| appendices | same formatting as the main report |

## 4. Evaluation criteria (40 points; one point = one percentage point of the course mark)

| criterion | weight | what scores high | what scores low |
|---|---|---|---|
| Impact | 10 | a meaningful NLP problem; who benefits; practical or scientific value; results show progress toward that value | importance or benefit vague, or claimed value not backed by the results |
| Approach and design | 20 | task clearly defined; data sources, preprocessing, models and methods fit the task; main choices justified | task or data poorly defined; methods do not fit or lack justification |
| Implementation of NLP methods | 30 | methods implemented and applied correctly; data processing, model use or adaptation and inference work as described and address the objectives | important parts missing or wrongly applied; implementation does not address the objectives |
| Evaluation and analysis | 25 | adequacy of evaluation and training data justified (relevance, quality, coverage, size) with separation against leakage; suitable metrics; relevant baselines or comparisons; clear reporting and interpretation; meaningful error analysis or representative examples | data unsuitable or adequacy unjustified, or leakage undermines the evaluation; evaluation incomplete; comparisons missing; conclusions not backed by the results |
| Clarity, specificity and formatting | 15 | concise, specific, well organised; required section order, formatting and four-page limit followed | vague, repetitive or poorly organised; structure, formatting or page limit not followed |

Credit follows the evidence in the report and the repository. Partial credit applies to substantive but incomplete work.

## 5. Evidence map

| criterion | where the evidence lives | state |
|---|---|---|
| Impact | Impact draft (section 8); dataset DS03 (58 poems, 1,328 hemistichs); the interface on the engine (`ui/` + `pipeline/serve_engine.py`); result tables in `results/` | draft written |
| Approach and design | task definition and two-step annotation pipeline (`docs/annotation_pipeline.md`); rule set (`docs/knowledge/METHODOLOGY.md`); ADRs 0003 to 0008 for method changes; model choice with its score definition (`docs/model_choice.md`); course methods with item numbers (`docs/course_methods_applied.md`) | ready |
| Implementation | engine in `src/emirati_poetry/`; data steps in `pipeline/`; evaluation stack in `pipeline/eval/`; ByT5 + LoRA, feature CRF, lexicon lookup, hosted models; local engine server connecting the interface (`pipeline/serve_engine.py`, `make serve` + `make ui-live`); tests in `tests/` and `ui/tests/` | ready; commit pending |
| Evaluation and analysis | protocol and leakage controls (`docs/knowledge/EVALUATION_PROTOCOL.md`: poem-level splits 15 / 14 / 29, poet-disjoint slice, 5 folds × 3 seeds, test run once); metric definitions with direction (`results/metrics_guide.md`); baselines and hosted rows (`results/llm_rows.md`, `results/model_summary.md`); uncertainty (`results/uq_reading.md`); error injection and error classes | test run done 19 Nov (`results/test_byt5.md`, experiment log M9) |
| Clarity and formatting | this file; page budget below | to be produced |

## 6. Page budget (4 pages main report)

| part | pages |
|---|---|
| title, author, abstract | 0.3 |
| 1 Motivation and objectives | 0.45 |
| 2 Deliverables | 0.25 |
| 3 Methods and implementation (annotation pipeline figure, models, choices, changes from the proposal) | 1.25 |
| 4 Evaluation and results (data adequacy, metrics, results table, baselines, error analysis) | 1.5 |
| 5 Conclusion | 0.25 |
| total | 4.0 |

References follow on page 5 and later. Appendices: the full annotation pipeline diagram, per-model tables, the metrics guide, extra
error examples. No verse is quoted anywhere; lines are cited by corpus id.

## 7. Checks before the PDF is produced

- Section order and headings exactly as in section 2; title, name and abstract on page 1.
- Every number comes from a file in `results/` or `docs/`; each table says whether higher or lower is better.
- Commit hash in section 2 is the one that holds the code and the numbers cited; working tree clean at that commit.
- Data and model links respect `RIGHTS.md` (book text is never published; link to derived, permitted material only).
- No key, token or `.env` value anywhere in the PDF or the repository.
- Fonts, sizes, spacing and margins verified on the rendered PDF, including captions (at least 10 pt) and page numbers (bottom right).

## 8. Impact draft (section 1 of the report)

This work addresses an under-resourced NLP problem: computational prosody and dialect understanding for Emirati Nabati poetry, an
art form held in high regard across the Arab world and by the UAE's leadership. The intended users are poets, teachers of poetry,
judging committees, general listeners, and young people who use the poems to stay connected to their national identity. The
scientific value is an expert-supervised phonetic gold set and an explainable rule engine for Gulf Arabic verse. The practical value is protecting the craft
of the form with checks that explain themselves.

The results show progress toward both. The rule engine accepts 93.4 % of the 1,326 scanned gold hemistichs (80.3 % under the strict
rules alone; higher is better). It names the meter when the poem matches a listed form and points each break to its letters. The ByT5 reading model learns the Emirati
pronunciation on held-out poems with a mark error of 0.062 (lower is better) and a seed spread under 0.01. A local interface
connects poets to the engine without sending their text off the device.

Wording to keep: the users and values named here are each backed by a number or a working component; no sentence claims more than
`results/` shows.

## 9. Interface on the engine

| piece | where |
|---|---|
| interface | `ui/` (React, TypeScript; Arabic first) |
| bridge | `pipeline/serve_engine.py`: local HTTP server on 127.0.0.1:8765; `/segment`, `/rhythm`, `/rhyme`, `/normalise`, `/pronounce`, `/retrieve` |
| run | `make serve` in one terminal, `make ui-live` in another (or `VITE_ENGINE_URL` in `ui/.env.local`, git-ignored) |
| live now | segmentation, rhythm check with break spans and the rhythm form's name, rhyme per verse line, spelling layers, search (BM25 and rule matchers) |
| reading model | text typed without marks is read first by ByT5 + LoRA (`pipeline/train_reading_model.py`: 632 development lines, 12 fixed epochs, seed 1; saved to `data/models/byt5_reading/`, git-ignored); such results carry the low-confidence flag |
| beats | each hemistich shown as short and long beats (ب –) with a Listen button (`ui/src/lib/beats.ts`, `ui/src/components/BeatStrip.tsx`) |
| not live yet | embedding search (no index built) |
