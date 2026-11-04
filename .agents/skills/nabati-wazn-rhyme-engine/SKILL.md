---
name: nabati-wazn-rhyme-engine
description: Use when scanning an Emirati Nabati shaṭr or poem after the reading is fixed - the Khalīlī / 0 string, the R1/R2/F1 checks, asbāb and awtād, taf'īlāt, baḥr and ṭārūq naming, ṣadr/ʿajuz consistency, kasr and print-typo candidates, qāfiya and rhyme structure, or the DS03-v3 outputs. Not for spelling normalisation, letter states or tashkeel (→ dialect-normalisation-and-pronunciation).
---

# Nabati wazn and rhyme engine — محرك الوزن والقافية

Deterministic scan of a confirmed or draft reading. No LLM anywhere in this skill. Read `docs/knowledge/METHODOLOGY.md` (the one place for all rules) and `docs/expert-rulings.md` (the dated log; it wins on conflict). `EXPERT_RULES_v3.md` and the BN notes are references. Dated rulings win on conflict. Unit names come only from v3 §6.

## Rule zero
The reading is read-only. Output goes to new files. Hash the owner fields before and after every run and abort on a difference. Compare readings only after Unicode normalisation. Never add a sukūn, vowel, ishbāʿ or tanwīn, and never re-read a word, to make a line fit.

## Workflow (v3 §11)
1. **S1-S2 Letter states → Khalīlī string.** `/` for every moving letter, `0` for every still one (madd included). Keep a per-symbol map: word index, L3 offset, L0 offset. The dialect skill owns the letter states; this skill starts at the string.
2. **S3 Hard checks.** R1: `///` never occurs, across word boundaries. R2: `00` only at the end of a word or the end of a shaṭr. F1: shaṭr ends on a moving letter. Record `rule_flags[] = {rule, symbol_span, L0_span}`; the shaṭr gets `status = review`.
3. **S4 Template library.** The v3 §8.2 forms (including الردح الممدود فا / فاع and الواقف) plus the guideline buḥūr after the §8.4 re-check, plus a pure-baḥr generator (one basic taf'īlah repeated n times). Data, not code: `tafilat` and `bahr_library` tables.
4. **S5 Consistency classes.** ṣadr and ʿajuz (mashṭūr: one class; mathlūth/marbūʿ: one class per part position, open question). Each class reference is the most frequent Khalīlī string among lines with no open rule flag. Ties: prefer a listed form, then an expert reading, else report both and set `review`.
5. **S6 Naming.** Match each class reference to the library; both classes in forms of one baḥr → that baḥr with a ṭārūq per class; shared templates by rhyme structure and bayt form (v3 §8.3); different or one-sided matches → `review`; no match → custom pattern (valid, report the nearest named form).
6. **S7 Line verdict.** equal to the reference → سليم; a different form of the same baḥr → `review: tarooq_mix`; anything else → كسر candidate with the differing symbols mapped to L0 character spans; a one-letter print/OCR fix that makes it fit → خطأ طباعي candidate (logged, never applied); open flags or unresolved readings → abstain (`review`).
7. **S8-S10 Display, qāfiya, poem summary.** Parse with the matched template into asbāb/awtād and taf'īlāt labels; check rhyme per `rhyme_structure`; flag `possible_dous`.

## Allowed licences (owner, 3 Nov 2026)
السجع and four licences from the book study (the second of two sūkūns voiced, tanwīn on a word-final consonant, khazm, ḍarb change) are **allowed** by the owner (METHODOLOGY §11). They are not in v3; Bu Nasser has not ruled (one question each, METHODOLOGY §13 Q9). They are applied to the Khalīlī string as alternatives and never change the reading. A line that fits through one is سليم with `licences_used` (licence, symbol, source). Always report two numbers: strict fit (v3 only) and fit with licences.

## Gotchas
- R1/R2/F1 are hard checks on the Khalīlī string. They are flags for the owner, never edits.
- Unit names come only from v3 §6. `//00` is "وتد مجموع + ساكن"; do not invent a name for it. No فاصلة unit ever appears (R1).
- The taf'īlah label comes from the matched template: `//0//0` is مفاعِلن in الهلالي and مُتَفْعِلن elsewhere. Identity is the Khalīlī string; the label is display only.
- Never emit the labels مفاعي or مستف (use فعولن and فاعل). The validator rejects them. الخبب is فعْلن `/0/0`, never فَعِلن.
- Consistency is ṣadr with ṣadrs and ʿajuz with ʿajuz. There is no Pattern A/B, no 2s and 3s, no divider rules, no group exclusivity, and no `pattern` or `numeric_2_3` field.
- Shared templates (v3 §8.3) are decided by rhyme structure and bayt form: الهلالي التام vs المنكوس (مهملة vs مضمومة), التغرودة vs الحدا vs الونّة. If unclear, report both.
- A ṣadr-ending mismatch in a مهملة poem is not a qāfiya kasr.
- Last-slot variants are allowed only where a baḥr lists them (rows 1b, 5b, 7a-c, 8b). Different forms of one baḥr in one class are `review: tarooq_mix`, not كسر, until Bu Nasser rules (v3 §13 Q4).
- الردح is a prefix of المسحوب; a Masḥūb shaṭr missing its last sabab looks like Radḥ. Poem-level consistency decides.
- A gold line is never changed to make a fixture pass. A confirmed fixture that does not match its named baḥr is a finding for Bu Nasser.
- Rhyme flaws (دوس, عسف) are evidence for a human, never an automatic verdict.
- Same-rhythm forms stay separate and the label follows the tashkeel of the last letter: ا → فاعلا, ن → فاعلن, ا+ن → فعلان, otherwise مستفع (owner, 3 Nov 2026, Q1).
- A poem of fewer than 7 abyat is a قطعة, not a قصيدة. `possible_dous` is raised only when the same rhyme word recurs within 7 abyat of its class; the meaning decides, so it is evidence, not a verdict. عسف is not detectable.
- A flagged (R1/R2/F1) line is never سليم, even if its string equals the reference; it is `review`.
- Report two fit numbers always: strict (v3 only) and with the allowed licences. Never one blended number.
- The two-sākin fold (`/00` inside a word → `/0/`) is applied BEFORE the class reference is chosen; the vote is on `khalili_metrical`, never on the raw string. Strict fit = the raw string equals the reference.
- Among forms sharing one string, primary taf'īlāt win (مستفعلن فاعلاتن فاعلن فعولن مفاعيلن before derived forms).
- Zihāf (§11.2) is foot-by-foot against the reference and drops a sabab's sākin only: مستفعلن→مفاعلن anywhere, مفاعيلن→مفاعلن in the ḥashw, فاعلاتن→فاعلات, خبب variants in الخبب. Never the watad. A zihāf in the last foot is `review: zihaf_at_end`. A watad shift (مستفعلن ⇄ فاعلاتن) is not a zihāf.

- `config/bayt_exclusions.tsv`: lines Asma excluded from a poem's metre (e.g. an epigraph bayt by another poet) are not scanned; the reading stays.

- Balancing (§11.3, `pipeline/balance_poems.py`): corrections come only from the owner's own move set; dry run by default, `--apply` writes with the no-regression assert; review workbook `DS03_balance_<date>.xlsx`.

- `poem.balance` (§11.4): pct_lines, pct_bayts, broken_bayts, band (balanced/minor/partial/weak). Never drop a poem for broken lines; report the size.

## Boundaries
- Not this skill: spelling, letter states, tashkeel choices, candidate pruning (→ dialect-normalisation-and-pronunciation); word suggestions (→ lexical skills).
- Emirati Nabati only; no Fuṣḥā meters or taf'īlāt logic.
- No verse in code, tests or docs: refer to «[بيت: corpus_id]». Strings of `/` and `0` are not verse.
- Do not decide open capstone questions or the v3 §13 questions; leave TODO(expert).

## Evals (one per Gotcha; run on symbol strings only)
| # | Input (symbols) | Expected |
|---|---|---|
| 1 | `/0///0` | R1 flag at the `///`; status review |
| 2 | word-mid `00`, cross-word `0|0` | R2 flag; word-final and shaṭr-final `00` pass |
| 3 | shaṭr ending in `/` | F1 flag; no ishbāʿ added |
| 4 | `//0/0/0` as a label request | never مفاعي; `//0/0` is فعولن |
| 5 | `/0/0` | label فاعل (not مستف); in الخبب فعْلن |
| 6 | `//0//0` in the Hilālī form 1b | label مفاعِلن; elsewhere مُتَفْعِلن |
| 7 | ṣadrs share string X, ʿajuz share Y ≠ X | all lines سليم, no pattern field |
| 8 | one ṣadr off its reference | kasr in that ṣadr only, L0 span returned |
| 9 | الهلالي string with مضمومة / مهملة | المنكوس / الهلالي |
| 10 | ṣadr rhyme differs in a مهملة poem | no qāfiya kasr |
| 11 | fits only via an allowed licence | سليم, `licences_used` filled; strict fit not counted |
| 12 | single-letter fix makes it fit | print-typo candidate logged, reading unchanged |
| 13 | `//00` | "وتد مجموع + ساكن", no invented name |
| 14 | owner field hash before/after a full run | identical |
| 15 | same rhyme word at bayt 1 and 5, and again at bayt 20 | `possible_dous` on 1 and 5 only |
| 16 | six abyat | `poem_kind: qita` |
| 17 | a line whose string equals the reference but carries R2 | `review` (rule_flag), never سليم |
| 18 | `/0` ending in ا vs ن (last letter) | label فاعلا vs فاعلن |
| 19 | three ṣadrs `/0/0//0…`, three `/0/00/0…` (same foot, phonetic `00`) | one reference `/0/0//0…`; all six سليم, three via two_sukun |
| 20 | ref مستفعلن×3, line مفاعلن مستفعلن مستفعلن | سليم, zihaf_used خبن foot 1 |
| 21 | ref مستفعلن×3, line … مفاعلن in the last foot | review zihaf_at_end |
