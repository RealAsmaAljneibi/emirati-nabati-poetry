---
name: dialect-normalisation-and-pronunciation
description: Use when touching spelling normalisation, the book-text → Emirati phonetic writing step (كتابة عروضية/صوتية), reading candidates, letter states, pronunciation correction, tashkeel handling, OCR/print-typo flags or text-to-raw offset maps. Not for 2/3 scanning, taf'īlāt, baḥr or qāfiya (→ nabati-wazn-rhyme-engine) or for word suggestions (→ lexical skills).
---

# Dialect normalisation and pronunciation — التطبيع الإملائي وتصحيح النطق

Phase 1 scope items 3 (spelling normalisation) and 4 (pronunciation
correction). This skill owns everything between `raw_book_text` and the
letter-state sequence that the wazn engine scans. It does NOT scan.

**Status (2 Nov 2026):** Bu Nasser may change the deterministic pipeline on
3 Nov 2026 (the 2s/3s layer may be dropped; the Khalīlī `/` and `0` layer
stays). This skill stops at letter states, so it is unaffected — but do not
add any 2/3 logic here. Re-check after the meeting and log the ruling in
docs/expert-rulings.md.

## Rule zero — the owner's text is protected (owner, 2 Nov 2026)
The owner has fully vocalised her readings. Anything she writes or confirms
— above all pronunciation and tashkeel — is NEVER deleted, overwritten,
re-ordered, re-vocalised or "normalised" in place by any agent, script or
model. Normalised forms are DERIVED COPIES in separate fields (L1/L2); her
fields are read-only for code. A disagreement is stored as a separate
reading or a logged flag for her to decide, never as an edit to hers.
CI must fail if a pipeline run changes any byte of an owner-authored or
owner-confirmed field.

## Binding sources (read in this order when they conflict)
1. docs/expert-rulings.md — dated rulings (owner and Bu Nasser).
2. references/dialect-rules.md of nabati-wazn-rhyme-engine — the owner's
   Emirati dialect rules. **Facts, not hypotheses.** Do not duplicate them
   here; read that file whenever you produce or check a reading.
3. docs/knowledge/NABATI_METERS_GUIDELINE.md — wins over any video/summary.
4. references/text-layers.md (this skill) — the layer contract and the
   normalisation profiles. Read it before changing any normaliser.
5. references/external-sources.md — CODA and the outside dialect skill:
   ideas and citations only, never binding, never data.

## The four text layers — never merge them
| Layer | Field | Who writes it | Used by |
|---|---|---|---|
| L0 book text | `raw_book_text` | the book (+ owner fixes in `src/emirati_poetry/config/text_corrections.tsv` only) | display, kasr spans |
| L1 search form | `norm_search` | `search` profile (deterministic) | BM25, dedup, retrieval, echo evidence |
| L2 engine form | `norm_engine` | `engine` profile (deterministic, minimal) | input to the reading model and rules |
| L3 Emirati phonetic writing | `reading` / `emirati_vocalized` | owner, expert, model, llm_draft | letter states → wazn engine |

Every L1/L2 string carries an **offset map back to L0**, so a kasr found on
L3 can be returned as a CHARACTER SPAN in `raw_book_text`.

Write it **as pronounced in Emirati dialect, not as spelled in MSA**
(owner rule, Oct 2026): e.g. لأجل → لجل, هذا → هاذا; diacritics go on the
phonetic spelling; no MSA iʿrāb; hamzat al-waṣl and other elisions in
connected speech (الدرج) are applied.

## Workflow

### A. Spelling normalisation (L0 → L1, L2)
1. Apply only owner-approved book typo fixes from `text_corrections.tsv`.
   Never add a row yourself; propose it to the owner.
2. Repair known extraction faults per book before anything else
   (Bin Mitrif reversed characters; Tannaf/Al-Majidi OCR) and log each
   repair rule with its book id.
3. Run the `search` profile for L1 and the `engine` profile for L2 (both
   defined in references/text-layers.md). One default tool: CAMeL Tools
   (`camel_tools.utils.normalize`, `dediac`) wrapped by our own functions —
   do not call it ad hoc from feature code.
4. Build the L0 offset map in the same function that changes the text.
5. **Gate:** round-trip test — for every record, mapping every L1/L2 char
   back gives a valid L0 index, and L2 with diacritics stripped equals L1's
   letter skeleton where the profiles agree.

### B. Pronunciation correction (L2 → L3 candidates)
"Correction" means **choosing the right reading of the poet's own words**,
never changing the words.
1. Rank existing readings: `expert` > `owner` > `model` > `llm_draft`
   (status `confirmed` > `draft` > `disputed`). Expert tashkeel is stored
   verbatim as its own reading.
2. If no confirmed reading exists, enumerate candidates with the owner's
   dialect rules (cluster holding vs epenthesis, guttural
   resyllabification, unwritten tanwīn al-kasr, variable-length particles,
   waṣl and madd shortening across words). The trained model (BiLSTM-CRF /
   ByT5 (Fine-Tashkeel) + LoRA) scores candidates; it may use raw context from the same poem
   but **never** the target blueprint or word locks.
3. Apply the poem-wide algorithm: anchors first → same word read the same
   way throughout the poem → one sub-dialect style per poem.
4. Anything still unresolved: flag `possible_print_typo` with the minimal
   fix as a **logged suggestion**. Never apply it silently.
5. Emit letter states (mutaḥarrik / sākin / madd / silent / added) with
   L0 offsets. Hand off to nabati-wazn-rhyme-engine.
6. **Gate:** every letter in L3 has exactly one state; every `added` letter
   (e.g. tanwīn al-kasr) cites the dialect rule that licensed it.

## Worked example (shape only)
Input «[بيت: corpus_id]», ṣadr with a word of the صبر pattern and a
«يا ال…» waṣl at a word boundary:
- L0 unchanged; L1 = skeleton for search; L2 = minimal engine form.
- Candidates for the صبر-type word: held cluster vs epenthetic vowel
  (owner rule). Waṣl: hamzat al-waṣl dropped, the long vowel before the
  sākin shortens (owner rule).
- If the poem already reads that word one way elsewhere (anchor), choose
  that reading here too.
- Output: one L3 reading per candidate with source and status, plus
  letter states with L0 offsets. No verdict — that is the engine's job.

## Gotchas
- **Owner's tashkeel is final.** Her hand transcription is never
  overwritten, re-vocalised or "improved" to make a line fit. Pre-fill
  suggestions into her `reading` column only as drafts she edits.
- **Unmarked letters (31 Oct 2026 ruling):** in the OWNER's readings an
  unmarked letter is dropped (not pronounced), except a madd letter after a
  short vowel. In Bu Nasser's readings unmarked letters are KEPT. Branch on
  `reading.source`, never on a global flag.
- **No blanket letter substitutions.** Never map every ج→ي, every ق→g/ج or
  every feminine -ك→چ/ج. These are word- and morpheme-specific; only the
  owner's dialect rules or a reading decide them.
- **Spelling ≠ phonetic writing.** Do not write phonetic forms back into
  L0/L1, and do not scan L0/L1. Do not force full vocalisation on display
  text.
- **Unicode normalisation reorders harakat.** NFC/NFD canonical ordering
  puts fatḥa/ḍamma/kasra before shaddah, so «shaddah+fatḥa» typed by the
  owner becomes «fatḥa+shaddah» — identical on screen and in sound, but a
  different byte string. Consequences: (1) never write the normalised form
  back into an owner field (Rule zero); (2) compare readings only after
  normalising BOTH sides, or identical readings look different (false
  "inconsistent reading" or false "changed by owner" flags); (3) build
  offset maps from the original string, not the normalised one.
- **Dediacritising is lossy.** `search` may strip harakat; `engine` must
  keep every haraka, sukūn and shaddah the owner or expert wrote.
- **Tatweel, ZWJ/ZWNJ, presentation forms (U+FB50–U+FEFF) and RTL marks**
  are removed in both profiles, but the offset map must still point to the
  original L0 characters.
- **Lone م (clipped ما) and look-alike Tannaf words stay as written**
  (owner ruling). Do not "correct" them to MSA.
- **Taghrūdah/mashṭūr lines** are one full bayt; do not expect an ʿajuz.
- **Attested vs provisional.** A pronunciation claim is either (a) an owner
  dialect rule, (b) an expert ruling, (c) a confirmed reading in data — or
  it is `TODO(expert)`. Never invent a dialect word, pronunciation or rule
  from memory or from a generic Gulf/MSA resource.
- **Poetic reading ≠ everyday speech (expert ruling, 2 Nov 2026).** A word
  can be read differently in poetry than in daily conversation. L3 is the
  POETIC reading. Never "correct" a reading toward how the word is said in
  everyday speech, and never use conversational dialect resources
  (dictionaries, chat corpora, dialect-writing skills, ASR of daily speech)
  as evidence for how a word is read in a poem.
- Spell "gharadh" with the final h. Cite prosody as "Expert Rules".

## Boundaries
- Scanning, 2/3 slicing, taf'īlāt, baḥr, Pattern A/B, qāfiya, verdicts →
  **nabati-wazn-rhyme-engine**.
- Writing/changing DS03 records, schema DS03-v2, splits →
  **emirati-poetry-dataset-builder**. This skill produces readings; the
  dataset builder stores them.
- Adding a new source text or lexicon → **heritage-provenance-and-rights**.
- Suggesting a different word or expression → lexical grounding
  (attested entries only). Pronunciation correction never swaps words.
- Any user-facing text → **emirati-poetry-ethics-guardrails**. Never
  rewrite a hemistich so it scans; never output a "corrected bayt".
- MSA style/linting skills (e.g. arabic-writing-skill) must NEVER be
  applied to L0–L3, verse, quoted poems, dialect words or tashkeel; they
  are for prose only (report, UI strings, explanations).
- Questions about how a word is pronounced that the rules don't cover →
  **expert-review-loop** (plain-Arabic question for Bu Nasser).

## Delta vs general-purpose LLMs
A general LLM reads sub-word tokens, normalises Emirati toward MSA, drops
or invents harakat, cannot apply tanwīn al-kasr, epenthesis or waṣl at the
letter level, and silently "fixes" words. This skill keeps four separate
layers with offset maps, applies the owner's binding dialect rules, never
overwrites human tashkeel, and logs every correction. Measured in
emirati-poetry-evaluation: letter-state accuracy and macro-F1 (rules vs
BiLSTM-CRF vs ByT5 vs LLM), reading exact match, span-offset accuracy, and
rate of unrequested word changes (target 0).

## Evaluation hooks
- letter-state accuracy / macro-F1 on confirmed readings (poem-level split)
- reading exact match per hemistich; per-book slices (Tannaf = robustness)
- offset round-trip pass rate = 100% (CI test)
- print-typo flag P/R on owner-noted typos
- unrequested word change rate = 0 (guardrail)

## TODO(owner)
- Adopt CODA* conventions for the `search` layer spelling, or keep a
  project-specific convention? (See references/external-sources.md.)
- Confirm the exact character list for each profile in
  references/text-layers.md.

## Resolved expert questions
- 2 Nov 2026 — «هل تختلف قراءة الكلمة في الشعر عن نطقها في الكلام
  اليومي؟» Answer: نعم. → Gotcha "Poetic reading ≠ everyday speech".
  Log in docs/expert-rulings.md.

## TODO(expert) — أسئلة لبو ناصر
- ما أبرز المواضع اللي تختلف فيها قراءة الشعر عن الكلام اليومي؟ نبي
  أمثلة من قصايد في المدونة (برقم القصيدة) عشان نضيفها كقواعد.
