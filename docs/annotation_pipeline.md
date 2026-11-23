# The annotation pipeline: Emirati Nabati readings

**Aim.** This note sets out how the DS03 readings were produced and why one annotator, supervised by poetry experts, produces
one labelling for this task. The target is written in prosodic writing (الكتابة العروضية), a formal phonetic system in which only
what is pronounced is written, and the poem's meter, rhyme and internal consistency fix the still-or-moving state of every letter.
The annotation is therefore a constrained transcription under written rules, checked line by line by a deterministic engine and
by the experts. Numbers come from the project's records (datasheet, change log, ruling log, pattern counts, fold reports); no verse
is quoted.

## 1. The pipeline in two steps

```mermaid
flowchart LR
  S1["Step 1 · hemistichs as written in the books<br/>58 poems · 1,328 hemistichs · layer L0"] --> S2["Step 2 · hemistichs written as pronounced in Emirati<br/>the annotation task: prosodic writing · layer L3"]
```

## 2. Step 1: hemistichs as written in the books

| | |
|---|---|
| sources | printed diwans of Emirati poets; 58 poems, 1,328 hemistichs |
| unit | the hemistich (شطر), cut from the page layout; WindowDiff 0.0007 against the hand-corrected layout (lower is better) |
| layer L0 | the book text as printed; changed only through a 75-row correction table of print and extraction errors |
| kept apart from L3 | the two layers are never merged (ADR-0003) |

## 3. Step 2: the annotation task, prosodic writing

```mermaid
flowchart TD
  A["2.1 identify candidate poems<br/>Emirati poets only; exchange poems share one group"] --> B["2.2 splits by poem<br/>train 15 / val 14 / test 29 poems; poet-disjoint test slice"]
  B --> C["2.3 three learning sessions with the poetry expert<br/>Dr. Aidha Masoud: notes, marked poems, dated rulings"]
  C --> D["2.4 general rules for prosodic writing<br/>eleven writing rules · hard checks · class reference · licences<br/>the deterministic pipeline, no language model"]
  D --> E["2.5 manual writing of the hemistichs as pronounced<br/>one spreadsheet, the only editing surface"]
  E --> F["2.6 deterministic scan of every reading<br/>Khalīlī string · R1 R2 F1 · class reference · verdict · rhyme"]
  F --> G["2.7 review workbook<br/>flags, break candidates, print-typo candidates, proposals with their moves"]
  G --> H["2.8 decisions applied line by line<br/>one script, dated tag, backup first"]
  H -->|re-scan| F
  H --> I["2.9 freeze<br/>git tag · SHA-256 · change log"]
```

- **2.1 Candidate poems.** Emirati poets only; linked exchange poems share one group and one split; lines by another poet inside a
  poem are excluded by a listed rule.
- **2.2 Splits.** By poem: 316 / 316 / 694 lines; a poet-disjoint test slice of 7 poems by 6 unseen poets; the test split was not
  opened for any decision during development.
- **2.3 Learning sessions.** Three sessions with the Nabati poetry expert [Dr. Aidha Masoud](https://elcinema.com/en/person/2117798)
  (Bu Nasser). His notes on Nabati meter (15 pages) are the rule source; his marked poems supplied the first examples, and 108
  lines started from his own marks. Each session's rulings are logged with their date and what they changed
  (`docs/expert-rulings.md`). A second poetry expert supervised the work alongside him.
- **2.4 General rules.** Eleven writing rules for prosodic writing (write what is pronounced; mark every pronounced consonant;
  long-vowel letters still by default; a doubled letter written twice; the added -n written; no line starts on a still letter);
  the hard checks R1/R2/F1; the class reference (first hemistichs share one string, second hemistichs another); five named
  licences; 24 documented marking patterns (P1–P24) with their counts. All of it is in one dated rule file, enforced by an engine
  with no language model and pinned by unit tests and a schema validator.
- **2.5 Manual writing.** The annotator wrote the hemistichs as pronounced in one spreadsheet; drafts (a lexicon of confirmed
  readings, then a hosted model) served as starting points that were corrected word by word. Origin of each final line:

| origin (last change per line) | lines |
|---|---|
| typed by the annotator, no template | 94 |
| drafts corrected word by word | 361 |
| drafts confirmed unchanged | 13 |
| writing-rule fixes and reviewer proposals accepted | 57 |
| edited by the annotator with the class template in view | 94 |
| engine proposals toward the class template, accepted by instruction, each listed with its move | 709 |

- **2.6–2.8 The loop.** Every reading is scanned; the annotator fields are hashed before and after, and a run that would change a
  reading aborts. Flags, break candidates, print-typo candidates (logged, never applied) and model-versus-annotator disagreements
  go to a dated review workbook; decisions return through one script with a dated tag and a backup; the data are re-scanned.
  Nothing enters the gold by another path.
- **2.9 Freeze.** Tag `ds03-freeze-2026-11-09`; SHA-256 of the workbook, readings, scans, verdicts, folds and the clean subset;
  a change log with one entry per change, audit or freeze.

## 4. Why one labelling: the phonetic argument

```mermaid
flowchart LR
  A[printed hemistich] --> B[per letter:<br/>pronounced or silent?<br/>still or moving?]
  B --> C[prosodic writing]
  C --> D[Khalīlī string<br/>/ moving · 0 still]
```

Each pronounced letter becomes one symbol; a hemistich is a string of about 10 to 14 symbols that must match the poem's other
hemistichs of the same position. The stages below narrow the reading until one string remains or the line is flagged.

```mermaid
flowchart TD
  A[printed hemistich] --> B[dialect candidates<br/>six ambiguities of the print]
  B --> C{hard checks R1 · R2 · F1<br/>no /// · 00 only at a word end · ends moving}
  C -->|violation| R[review: flagged, never edited]
  C --> D{class reference<br/>same string as the poem's other hemistichs of that position}
  D -->|different, no licence| R
  D --> E{rhyme on the pronunciation}
  E -->|departs| R
  E --> S[one reading: sound سليم]
```

| pillar | what it means here | evidence |
|---|---|---|
| **Prosodic writing is a formal phonetic system** | what is pronounced is written, what is not is dropped; each pronounced letter maps to one Khalīlī symbol and to the short/long beats (ب –) of the expert's notation | eleven rules fixed before annotation; 19 hand-marked hemistichs as worked examples |
| **Meter, rhyme and consistency are deterministic constraints** | hard checks, class reference and rhyme decide the still-or-moving state of every letter; a pronunciation that changes a syllable count breaks the meter and is flagged; marks on moving letters follow the documented patterns and the poem's consistency | 1,238 of 1,326 gold hemistichs sound (93.4 %); rhyme-breach detector AP 0.99 |
| **An explicit, versioned guideline** | one dated rule file; rules enforced, patterns counted; named licences; documented edge cases; tests and validator; penalty costs derived from counts | the methodology file, the ruling log, the engine tests |
| **Expert supervision** | two Nabati poetry experts supervised the work; three learning sessions; dated rulings written into the rules; 108 lines from the expert's own marks | ruling log of about 50 dated entries |

| fit tier on the frozen gold (1,326 scanned hemistichs) | lines | share |
|---|---|---|
| strict (string equals the class reference) | 1,065 | 80.3 % |
| with the five allowed licences | 1,215 | 91.6 % |
| with the deviation layer | 1,238 | 93.4 % |
| break candidate or open flag (listed) | 88 | 6.6 % |

## 5. Quality control

| check | value | direction |
|---|---|---|
| constraint fit of the frozen gold | 80.3 / 91.6 / 93.4 % (three tiers) | higher is better |
| expert-marked lines as known answers | 108 lines started from the expert's own marks and were completed under his permission | — |
| intra-annotator consistency, words written three or more times | mark class differs from the word's usual one: first letter 0.6 %, inside 4.0 %, last letter 4.5 % | lower is better |
| learnability: ByT5 trained on the readings, held-out (5 poem folds × 3 seeds, 632 lines) | mark error 0.062 · still-letter recall 0.906 · letter error 0.124 · seed spread < 0.01 | lower error, higher recall is better |
| clean subset evaluated apart | 541 lines (train 122 / val 135 / test 284) whose last change involved no template | — |

Rules the annotator did not write accept over nine lines in ten of the gold; a small model learns the readings from about 500 lines
with a seed spread under 0.01, which shows that the labels are systematic. Provenance: three rule rounds, each archived; one
decision record per method change (ADR-0003 to ADR-0008); a dated tag on every reading change; a backup before every write; two
freezes with hashes; a prediction logged before each model run.

## 6. Mapping to the course labelling guideline

| guideline item | here |
|---|---|
| conceptualise; schema; edge cases | two-level sequence label; eleven rules + Khalīlī encoding; six ambiguities and 24 patterns documented (§3–§4) |
| instruct annotators; consolidate updates; manage cognitive load | one dated rule file; rulings written in the day they are made; rules and patterns in separate blocks; one English term per concept |
| aggregation; monitor agreement; baseline models | one labelling under rules and expert supervision, decisions recorded; consistency and learnability checks (§5); lexicon, CRF and ByT5 on the golden set |
| pre-, in-, post-task QC | learning sessions with the expert, pilot and worked examples; hard checks on every line and 108 expert-marked lines as known answers; review loop with dated tags |
| labelling with language models; fine-tuning; active learning / hybrid routing | drafts corrected, never gold; hosted baselines evaluated apart with no lexicon; ByT5 + LoRA, 5 folds × 3 seeds, test once; per-line uncertainty with a rejection curve routes doubtful lines to review |
| improving agreement | confirmed lines as few-shot examples; expert calibration; three rule rounds |

## 7. One slide

**Two steps, one phonetic system, every change on record.**
- Step 1: hemistichs as written in the books; Step 2: hemistichs written as pronounced, in prosodic writing.
- Meter, rhyme and class consistency fix the still-or-moving state of every letter; a deterministic engine flags every departure; 93.4 % of the gold fits, three tiers reported apart.
- Two poetry experts supervised the work: three learning sessions, dated rulings, 108 lines from the expert's own marks.
- Every change is tagged, backed up and logged; the test split was never opened.
