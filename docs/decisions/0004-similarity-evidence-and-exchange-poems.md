# ADR-0004: Similarity evidence treats exchange poems as a relation; D1 and D2

Date: 2026-10-29
Status: Accepted (owner decisions, 29 Oct 2026). These are the owner's answers, not expert rulings: they do not belong in `docs/expert-rulings.md`.

## Context
Phase 1 builds a reuse checker that gives evidence for a human to weigh, never a verdict. In Phase 1 the user-facing name is
"similarity evidence" (أدلة التشابه). Exchange poems (mujarah, mushakah, maradda) share form by design (rawī, qāfiya, a compatible
rhythm) and sometimes quote each other. Reuse of wording, not of form, is what the score measures.

## Decisions
**Naming (owner, 29 Oct 2026).** `exchange_type` in the session prompt means `link_type` (ADR-0002). No new column and no renamed data.
The `exchange_type` column of `DS01_dialogue_links.csv` already carries the same spellings and maps one to one:

| `DS01_dialogue_links.csv` `exchange_type` | `link_type` |
|---|---|
| `mushakah`, `maradda`, `mujarah` | the same |
| `none` | empty |

`riwaya` exists only in `link_type`. `relationship` values (`is_reply_to`, `initiates_dialogue`, `is_mujarah_of`, `has_mujarah`, `is_follow_up_of`)
are not mapped. **`addressee` is not a reuse relation and never maps to `known_exchange`.**

**D1.** In maradda, and in exchange poems generally, quoting the other poet's hemistich is legitimate reuse. Inside a known exchange pair
(same `group_id`, `link_type` in mujarah / mushakah / maradda) a match that covers a whole hemistich of the other poem
(`thresholds.quote_min_hemistich_fraction`) is labelled `quoted_in_exchange` (تضمين في مساجلة), is excluded from the concern score, and
stays visible as evidence. Other matches inside the pair are `known_exchange` (excluded).

**D2.** Heading cues that mark an exchange poem come from the corpus's own headings, not from a hand-written list.
`pipeline/mine_exchange_cues.py` mines the DS01 titles of poems already linked by `group_id` + `link_type` (train and val only) and writes
candidate words with counts. The owner reviews them. Only approved cues go into `src/emirati_poetry/config/exchange_cues.approved.toml`.
While that file is empty, no poem is ever `possible_exchange`. Nothing is hard-coded.

## Rules the checker follows
- Labels, in order: `riwaya_variant` → `known_exchange` / `quoted_in_exchange` → `possible_exchange` (routes to /curation, never flagged) →
  `self_reuse` → `formulaic` (excluded) → `concern` (evidence only).
- Rhyme words (last word of each ʿajuz) are masked from fingerprints and word n-grams. Rhythm similarity is never a matcher.
- Formulaic stoplist and cue candidates are built from train and validation only; the test split is never read for rules, thresholds or exclusions.
- The test split stays untouched; evaluation runs on validation.
- Links between poems are made only by the owner or curation. Nothing here invents one.

## Open
- TODO(expert): dialect folds that are safe for matching (L4); definitions of the four link types (see ADR-0002).
- The rawī used for "same rhyme" is an approximation (last letter of the ʿajuz's last word after one final long vowel). TODO(expert).
- `riwaya_variant` is excluded from the concern score here; the owner has not said so explicitly.
