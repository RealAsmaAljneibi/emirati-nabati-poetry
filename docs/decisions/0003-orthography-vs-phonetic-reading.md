# ADR-0003: Two text layers — orthography (الكتابة الإملائية) and phonetic reading (الكتابة الصوتية)

Date: 2026-10-28
Status: Accepted (owner, 28 Oct 2026); dialect rules TODO(expert)

## Context
The books are almost undiacritized (2–6% of letters carry a mark). Standard orthography with standard
diacritics leads any tool (a letter-state tagger, an LLM, a TTS engine) to read Nabati verse as MSA: it
applies MSA endings (إعراب) and MSA spellings, which breaks both the Emirati pronunciation and the
poem's within-poem rhythm (الإيقاع). The owner's brief (28 Oct 2026) requires a phonetic layer that
is written exactly as the verse is recited, even where that violates standard spelling.

## Decision
Every hemistich carries two layers, never merged:

| Layer | Column | What it is | Who writes it |
|---|---|---|---|
| Orthography | `original_text` | The book as printed. Never edited by the reading pipeline. | Extraction (DS01) |
| Phonetic reading | `reading` | The hemistich as recited in connected speech, with phonetic diacritics. | The owner, ruled on by Bu Nasser |

Rules for `reading` (owner's brief, adapted to this repo's terminology):
1. **Grapheme-to-phoneme spelling.** Write words as they are pronounced in the dialect, even against
   standard spelling. Owner's examples: لأجل is read as لجل; هذا as هاذا. TODO(expert): Bu Nasser confirms
   each mapping before it is applied automatically.
2. **Emirati phonetic lexicon.** A written→spoken lookup table is built only from attested readings:
   `pipeline/ds03_states.py` harvests word pairs where the reading differs from the book spelling, with the
   hemistich_ids they come from (`data/ds03/tables/DS03_lexicon_candidates.csv`, status
   `proposed - TODO(expert)`). Only entries Bu Nasser approves may be applied automatically; no entry is
   generated or guessed.
3. **Phonetic diacritization.** Diacritics go on the phonetic spelling, not on the book spelling, and
   follow the dialect's vowels, not MSA grammatical endings.
4. **Elision in connected speech (الدرج).** Letters dropped in recitation (e.g. hamzat al-waṣl) are left
   out of `reading`; sounds pronounced but not written are written in. `pipeline/ds03_states.py` reports both as
   character spans in `original_text` (`drop` / `add` / `change`).

Uses of the reading layer:
- **Phase 1 (Nov 2026):** DS03 letter-state gold (`states` derived by the Khalīlī convention), the
  rhythm-consistency and kasr evaluation, and pronunciation correction (item 4).
- **Later (read-aloud / TTS, capstone or demo):** the TTS input is `reading`, never `original_text`.
  Read-aloud voices real, sourced poems only; it never produces new verse. ElevenLabs remains a later
  demo item.

## Consequences
- Rhythm checking no longer depends on guessing pronunciation from unvowelled MSA spelling.
- Every dialect pronunciation in the system has a source (a hemistich_id) and an expert ruling.
- The cost is the owner's typing time (~850 hemistichs for DS03 val + test) and Bu Nasser's time on
  the rows marked `disputed`.
- Standard Arabic NLP tools (CAMeL Tools diacritizers, MSA G2P) may be used only as baselines to beat,
  not as the source of the reading layer.
- Files: `pipeline/build_ds03_readings.py`, `pipeline/ds03_states.py`, `data/ds03/owner/prosodic_emirati_pronunciation.xlsx` (git-ignored),
  `docs/datasheet_DS03.md`.

## Amendment 2026-10-29 (owner)
- **Long-vowel letters.** ا و ي ى are sākin by default: unmarked or with a sukūn gives the same state `0`, whatever vowel comes before. This replaces "after its own vowel" in the encoding. Tests: `tests/test_ds03_states.py`.
- **Word-final letters.** The last letter of a word is sākin by default in the Emirati dialect (owner): unmarked or with a sukūn gives `0`. A consonant inside a word still needs its mark.
- **Alignment.** ى matches ا or ي (the alignment with fewer edits wins) because the owner writes ى as ا (حَتَّا). Quotation marks are ignored like spaces; names keep them in `reading`.
- **Full rule list** with examples: `docs/conventions/reading-marking.md`. A checker flags only a consonant with no mark and the forbidden characters (tatweel, hyphen, Latin letters, digits): `pipeline/check_reading_conventions.py`.
- **Drafts.** A model may propose marks for rows the owner reviews (`pipeline/prefill_reading.py`); its output goes to `reading_suggested`, stays `draft` and is never gold. Test-split rows are marked by hand only. The 19 hand-marked MIT-0016 rows are the examples. A `train` sheet (MIT-0035, 20 hemistichs, drafts and few-shot checks only, not exported as gold) was added at the owner's request on 29 Oct 2026; the pilot is measured before the model touches val.
