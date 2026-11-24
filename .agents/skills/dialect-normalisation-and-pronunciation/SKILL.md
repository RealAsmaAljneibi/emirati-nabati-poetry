---
name: dialect-normalisation-and-pronunciation
description: Use when touching spelling normalisation, the book-text → Emirati phonetic writing step (كتابة عروضية/صوتية), reading candidates, letter states, pronunciation correction, tashkeel handling, OCR/print-typo flags or text-to-raw offset maps. Not for scanning (Khalīlī /0, R1/R2, asbāb/awtād), taf'īlāt, baḥr or qāfiya (→ nabati-wazn-rhyme-engine) or for word suggestions (→ lexical skills).
---

# Dialect normalisation and pronunciation — التطبيع الإملائي وتصحيح النطق

This skill covers Phase 1 scope items 3 (spelling normalisation) and 4 (pronunciation correction). It owns everything between `raw_book_text` and the letter-state sequence that the wazn engine scans. It does NOT scan.

**Status (3 Nov 2026):** Bu Nasser's rulings of 3 Nov 2026 changed how lines are scanned. The new method is the Khalīlī `/` `0` string → R1/R2 → asbāb and awtād → baḥr templates, with every ṣadr checked against the poem's ṣadrs and every ʿajuz against its ʿajuz. It is set out in Expert Rules v3.1, `docs/knowledge/EXPERT_RULES_v3.md`.

- The 2s/3s and Pattern A/B are dropped project-wide. Never add 2/3 logic anywhere.
- This skill still stops at letter states, so its workflow is unchanged.
- Two new hard rules (R1, R2) now run on the engine side right after letter states; see Gotchas.

**One place to read:** `docs/knowledge/METHODOLOGY.md` (the owner's reading rules and general patterns are in its §3). `EXPERT_RULES_v3.md` is a reference.

## Rule zero — the owner's text is protected (owner, 2 Nov 2026)

The owner has fully vocalised her readings. Anything she writes or confirms, above all pronunciation and tashkeel, is NEVER deleted, overwritten, re-ordered, re-vocalised or "normalised" in place by any agent, script or model.

- Normalised forms are DERIVED COPIES in separate fields (L1/L2). Her fields are read-only for code.
- A disagreement is stored as a separate reading or a logged flag for her to decide, never as an edit to hers.
- CI must fail if a pipeline run changes any byte of an owner-authored or owner-confirmed field.

## Binding sources (read in this order when they conflict)

1. **docs/expert-rulings.md**: dated rulings (owner and Bu Nasser).
2. **references/dialect-rules.md** of nabati-wazn-rhyme-engine: the owner's Emirati dialect rules.
   - They are **facts, not hypotheses**.
   - Do not duplicate them here; read that file whenever you produce or check a reading.
3. **docs/knowledge/EXPERT_RULES_v3.md**:
   - §3 phonetic writing (ما يُنطق يُكتب، وما لا يُنطق لا يُكتب, with Bu Nasser's examples)
   - §4 letter states → symbols
   - §5 R1/R2/R3/F1

   It wins over any video or summary.
4. **docs/knowledge/NABATI_METERS_GUIDELINE.md**: where it does not conflict with v3.
5. **references/text-layers.md** (this skill): the layer contract and the normalisation profiles. Read it before changing any normaliser.
6. **references/external-sources.md**: CODA and the outside dialect skill. Ideas and citations only; never binding, never data.

## The four text layers — never merge them

| Layer | Field | Who writes it | Used by |
|---|---|---|---|
| L0 book text | `raw_book_text` | the book (+ owner fixes in `src/emirati_poetry/config/text_corrections.tsv` only) | display, kasr spans |
| L1 search form | `norm_search` | `search` profile (deterministic) | BM25, dedup, retrieval, echo evidence |
| L2 engine form | `norm_engine` | `engine` profile (deterministic, minimal) | input to the reading model and rules |
| L3 Emirati phonetic writing | `reading` / `emirati_vocalized` | owner, expert, model, llm_draft | letter states → wazn engine |

Every L1/L2 string carries an **offset map back to L0**, so a kasr found on L3 can be returned as a CHARACTER SPAN in `raw_book_text`.

**Write it as pronounced in Emirati dialect, not as spelled in MSA** (owner rule, Oct 2026; Bu Nasser's notes p.12 say the same).

- Examples: لأجل → لجل, هذا → هاذا, الذي → اللذي, قلبٍ → قلبن, جمال الشمس → جمالشْشَمس.
- Diacritics go on the phonetic spelling.
- No MSA iʿrāb.
- Hamzat al-waṣl and other elisions in connected speech (الدرج) are applied.

## Workflow

### A. Spelling normalisation (L0 → L1, L2)

1. Apply only owner-approved book typo fixes from `text_corrections.tsv`. Never add a row yourself; propose it to the owner.
2. Repair known extraction faults per book before anything else (Bin Mitrif reversed characters; Tannaf/Al-Majidi OCR). Log each repair rule with its book id.
3. Run the `search` profile for L1 and the `engine` profile for L2 (both defined in references/text-layers.md).
   - One default tool: CAMeL Tools (`camel_tools.utils.normalize`, `dediac`), wrapped by our own functions.
   - Do not call it ad hoc from feature code.
4. Build the L0 offset map in the same function that changes the text.
5. **Gate:** round-trip test.
   - For every record, mapping every L1/L2 char back gives a valid L0 index.
   - L2 with diacritics stripped equals L1's letter skeleton where the profiles agree.

### B. Pronunciation correction (L2 → L3 candidates)

"Correction" means **choosing the right reading of the poet's own words**, never changing the words.

1. Rank existing readings:
   - by source: `expert` > `owner` > `model` > `llm_draft`;
   - then by status: `confirmed` > `draft` > `disputed`.

   Expert tashkeel is stored verbatim as its own reading.
2. If no confirmed reading exists, enumerate candidates with the owner's dialect rules:
   - cluster holding vs epenthesis
   - guttural resyllabification
   - unwritten tanwīn al-kasr
   - variable-length particles
   - waṣl and madd shortening across words

   Then:
   - Drop any candidate that breaks R1 or R2 (EXPERT_RULES_v3 §5). Call the engine's phonotactics check; do not re-implement it.
   - The trained model (BiLSTM-CRF / ByT5 (Fine-Tashkeel) + LoRA) scores the remaining candidates.
   - It may use raw context from the same poem, but **never** the poem's reference strings or word locks.
3. Apply the poem-wide algorithm: anchors first → same word read the same way throughout the poem → one sub-dialect style per poem.
4. For anything still unresolved, flag `possible_print_typo` with the minimal fix as a **logged suggestion**. Never apply it silently.
5. Emit letter states (mutaḥarrik / sākin / madd / silent / added) with L0 offsets. Hand off to nabati-wazn-rhyme-engine.
6. **Gate:**
   - Every letter in L3 has exactly one state.
   - Every `added` letter (e.g. tanwīn al-kasr) cites the dialect rule that licensed it.
   - The engine then runs R1/R2/R3/F1 on the Khalīlī string. For an owner or expert reading, a violation is a FLAG for the owner, never an edit.

## Worked example (shape only)

Input «[بيت: corpus_id]»: a ṣadr with a word of the صبر pattern and a «يا ال…» waṣl at a word boundary.

- **Layers:** L0 unchanged; L1 = skeleton for search; L2 = minimal engine form.
- **Candidates for the صبر-type word:** held cluster vs epenthetic vowel (owner rule).
  - A held cluster at the end of the word gives `00` at the word end, which R2 allows.
- **Waṣl:** hamzat al-waṣl is dropped, and the long vowel before the sākin shortens (owner rule; R2 forbids two sākins across a word boundary).
- **Anchor:** if the poem already reads that word one way elsewhere, choose that reading here too.
- **Output:** one L3 reading per candidate with source and status, plus letter states with L0 offsets. No verdict; that is the engine's job.

## Gotchas

- **Owner's tashkeel is final.** Her hand transcription is never overwritten, re-vocalised or "improved" to make a line fit. Pre-fill suggestions into her `reading` column only as drafts she edits.
- **R1/R2 flags are not edits (3 Nov 2026).**
  - R1: never three moving letters in a row.
  - R2: two sākins only at the end of a word or the end of a shaṭr.

  A violation in an owner or expert reading goes to the owner as a flag; her reading stays as it is. Prune candidates with R1/R2 only when the line has no confirmed reading.
- **Unmarked letters (31 Oct 2026 ruling).** Branch on `reading.source`, never on a global flag.
  - In the OWNER's readings, an unmarked letter is dropped (not pronounced), except a madd letter after a short vowel.
  - In Bu Nasser's full readings, unmarked consonants are KEPT and count as sākin. His definition: a letter carrying no vowel is sākin.
- **Bu Nasser's notes are book text, not readings.** The example verses in his notes (source BN-NOTES-2026-11, pp.13–14) carry only selective tashkeel.
  - Store them as L0 with his marks verbatim.
  - The owner writes each L3 reading, keeping every mark he wrote.
  - Never complete his marks automatically.
- **No blanket letter substitutions.** Never map every ج→ي, every ق→g/ج or every feminine -ك→چ/ج. These are word- and morpheme-specific; only the owner's dialect rules or a reading decide them.
- **Spelling ≠ phonetic writing.** Do not write phonetic forms back into L0/L1, and do not scan L0/L1. Do not force full vocalisation on display text.
- **Unicode normalisation reorders harakat.** NFC/NFD canonical ordering puts fatḥa/ḍamma/kasra before shaddah, so «shaddah+fatḥa» typed by the owner becomes «fatḥa+shaddah». It looks and sounds the same but is a different byte string. Consequences:
  1. Never write the normalised form back into an owner field (Rule zero).
  2. Compare readings only after normalising BOTH sides. Otherwise identical readings look different, giving false "inconsistent reading" or false "changed by owner" flags.
  3. Build offset maps from the original string, not the normalised one.
- **Dediacritising is lossy.** `search` may strip harakat; `engine` must keep every haraka, sukūn and shaddah the owner or expert wrote.
- **Invisible characters are removed in both profiles, but the offset map must still point to the original L0 characters.** These are tatweel, ZWJ/ZWNJ, presentation forms (U+FB50–U+FEFF) and RTL marks. Bu Nasser's notes use heavy tatweel inside verses.
- **Lone م (clipped ما) and look-alike Tannaf words stay as written** (owner ruling). Do not "correct" them to MSA.
- **Bayt forms:** a Taghrūdah/mashṭūr shaṭr is a full bayt, so do not expect an ʿajuz. A Wanna bayt is often مثلوث (three parts).
- **Attested vs provisional.** A pronunciation claim must be one of:
  - (a) an owner dialect rule;
  - (b) an expert ruling;
  - (c) a confirmed reading in data;
  - otherwise it is `TODO(expert)`.

  Never invent a dialect word, pronunciation or rule from memory or from a generic Gulf/MSA resource.
- **Poetic reading ≠ everyday speech (expert ruling, 2 Nov 2026).** A word can be read differently in poetry than in daily conversation. L3 is the POETIC reading.
  - Never "correct" a reading toward how the word is said in everyday speech.
  - Never use conversational dialect resources (dictionaries, chat corpora, dialect-writing skills, ASR of daily speech) as evidence for how a word is read in a poem.
- **No 2/3 logic.** The 2s/3s were dropped on 3 Nov 2026. Do not slice, label or validate readings with 2s and 3s.
- Spell "gharadh" with the final h. Cite prosody as "Expert Rules".

## Boundaries

- **→ nabati-wazn-rhyme-engine:** the Khalīlī string, R1/R2/R3/F1, asbāb/awtād, taf'īlāt, baḥr, ṣadr/ʿajuz consistency, qāfiya and verdicts.
- **→ emirati-poetry-dataset-builder:** writing or changing DS03 records, schema DS03-v3 and splits. This skill produces readings; the dataset builder stores them.
- **→ heritage-provenance-and-rights:** adding a new source text or lexicon.
- **→ lexical grounding (attested entries only):** suggesting a different word or expression. Pronunciation correction never swaps words.
- **→ emirati-poetry-ethics-guardrails:** any user-facing text. Never rewrite a hemistich so it scans; never output a "corrected bayt".
- **Never apply MSA style or linting skills** (e.g. arabic-writing-skill) to L0–L3, verse, quoted poems, dialect words or tashkeel. They are for prose only (report, UI strings, explanations).
- **→ expert-review-loop:** questions about how a word is pronounced that the rules don't cover (a plain-Arabic question for Bu Nasser).

## Delta vs general-purpose LLMs

**A general LLM:**
- reads sub-word tokens
- normalises Emirati toward MSA
- drops or invents harakat
- cannot apply tanwīn al-kasr, epenthesis or waṣl at the letter level
- silently "fixes" words

**This skill:**
- keeps four separate layers with offset maps
- applies the owner's binding dialect rules
- never overwrites human tashkeel
- logs every correction

**Measured in emirati-poetry-evaluation:**
- letter-state accuracy and macro-F1 (rules vs BiLSTM-CRF vs ByT5 vs LLM)
- reading exact match
- Khalīlī string exact match
- span-offset accuracy
- the rate of unrequested word changes (target 0)

## Evaluation hooks

- letter-state accuracy / macro-F1 on confirmed readings (poem-level split)
- reading exact match and Khalīlī string exact match per shaṭr; per-book slices (Tannaf = robustness)
- R1/R2 flag rate on owner readings (each flag reviewed by the owner)
- offset round-trip pass rate = 100% (CI test)
- print-typo flag P/R on owner-noted typos
- unrequested word change rate = 0 (guardrail)

## TODO(owner)

- Adopt CODA* conventions for the `search` layer spelling, or keep a project-specific convention? (See references/external-sources.md.)
- Confirm the exact character list for each profile in references/text-layers.md.

## Resolved expert questions

- **2 Nov 2026** — «هل تختلف قراءة الكلمة في الشعر عن نطقها في الكلام اليومي؟» Answer: نعم.
  - Led to the Gotcha "Poetic reading ≠ everyday speech". Log in docs/expert-rulings.md.
- **3 Nov 2026** — R1 (no more than two moving letters in a row) and R2 (two sākins only at the end of a word or shaṭr); the 2s/3s and Pattern A/B dropped.
  - Led to the R1/R2 Gotcha, candidate pruning in step B.2, and the gate in step B.6. Log in docs/expert-rulings.md.

## TODO(expert) — أسئلة لبو ناصر

- ما أبرز المواضع اللي تختلف فيها قراءة الشعر عن الكلام اليومي؟ نبي أمثلة من قصايد في المدونة (برقم القصيدة) عشان نضيفها كقواعد.
- إذا آخر حرف في الشطر عليه حركة وما انكتب الإشباع، نحسبه ممدود ولا لازم ينكتب؟ (EXPERT_RULES_v3 §13 س٦)
