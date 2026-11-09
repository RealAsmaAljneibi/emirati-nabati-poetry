---
name: nabati-wazn-rhyme-engine
description: Use when scanning an Emirati Nabati shaṭr or poem after the reading is fixed - the Khalīlī / 0 string, the R1/R2/R3/F1 checks, asbāb and awtād, taf'īlāt, baḥr and ṭārūq naming, ṣadr/ʿajuz consistency, kasr and print-typo candidates, qāfiya and rhyme structure, or the DS03-v3 outputs. Not for spelling normalisation, letter states or tashkeel (→ dialect-normalisation-and-pronunciation).
---

# Nabati wazn and rhyme engine — محرك الوزن والقافية

Deterministic scan of a confirmed or draft reading. No LLM anywhere in this skill. Read `docs/knowledge/METHODOLOGY.md` (the one place for all rules) and `docs/expert-rulings.md` (the dated log; it wins on conflict). `EXPERT_RULES_v3.md` and the BN notes are references. Dated rulings win on conflict. Unit names come only from v3 §6.

## Rule zero
The reading is read-only. Output goes to new files. Hash the owner fields before and after every run and abort on a difference. Compare readings only after Unicode normalisation. Never add a sukūn, vowel, ishbāʿ or tanwīn, and never re-read a word, to make a line fit.

## Workflow (v3 §11)
1. **S1-S2 Letter states → Khalīlī string.** `/` for every moving letter, `0` for every still one (madd included). Keep a per-symbol map: word index, L3 offset, L0 offset. The dialect skill owns the letter states; this skill starts at the string.
2. **S3 Hard checks.** R1: `///` never occurs, across word boundaries. R2: `00` only at the end of a word or the end of a shaṭr. R3: the first symbol is `/` (Bu Nasser, 6 Nov 2026). F1: shaṭr ends on a moving letter. Record `rule_flags[] = {rule, symbol_span, L0_span}`; the shaṭr gets `status = review`.
3. **S4 Template library.** The v3 §8.2 forms (including الردح الممدود فا / فاع and الواقف) plus the guideline buḥūr after the §8.4 re-check, plus a pure-baḥr generator (one basic taf'īlah repeated n times). Data, not code: `tafilat` and `bahr_library` tables.
4. **S5 Consistency classes.** ṣadr and ʿajuz (mashṭūr: one class; mathlūth/marbūʿ: one class per part position, open question). Each class reference is the most frequent Khalīlī string among lines with no open rule flag. Ties: prefer a listed form, then an expert reading, else report both and set `review`.
5. **S6 Naming.** Match each class reference to the library; both classes in forms of one baḥr → that baḥr with a ṭārūq per class; shared templates by rhyme structure and bayt form (v3 §8.3); different or one-sided matches → `review`; no match → custom pattern (valid, report the nearest named form).
6. **S7 Line verdict.** equal to the reference → سليم; a different form of the same baḥr → `review: tarooq_mix`; anything else → كسر candidate with the differing symbols mapped to L0 character spans; a one-letter print/OCR fix that makes it fit → خطأ طباعي candidate (logged, never applied); open flags or unresolved readings → abstain (`review`).
7. **S8-S10 Display, qāfiya, poem summary.** Parse with the matched template into asbāb/awtād and taf'īlāt labels; check rhyme per `rhyme_structure`; flag `possible_dous`.

## Allowed licences (owner, 3 Nov 2026)
السجع and four licences from the book study (the second of two sūkūns voiced, tanwīn on a word-final consonant, khazm, ḍarb change) are **allowed** by the owner (METHODOLOGY §11). They are not in v3; Bu Nasser has not ruled (one question each, METHODOLOGY §13 Q9). They are applied to the Khalīlī string as alternatives and never change the reading. A line that fits through one is سليم with `licences_used` (licence, symbol, source). Always report two numbers: strict fit (v3 only) and fit with licences.

## Gotchas
- R1/R2/R3/F1 are hard checks on the Khalīlī string. They are flags for the owner, never edits.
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
- `/0//0` is always فاعلن: فاعلا was cancelled by Bu Nasser on 6 Nov 2026 (as مستف and مفاعي before it). The one tashkeel-decided pair left is `/0/00`: ا+ن → فعلان, otherwise مستفع.
- Syllable writing (display only, Bu Nasser 6 Nov 2026): ب = `/`, – = `/0`, 0 = a still letter left alone (`/00` → `– 0`); `wazn/notation.py`. The `/0` string stays the identity.
- The separator ` | ` between feet is essential (Bu Nasser via Asma, 9 Nov 2026) and is written for EVERY line in BOTH writings: `khalili_divided` and `khalili_syllabic` (line), `references_divided` / `references_syllabic` (class), with `division.origin` (form / reference / line / reference_aligned) and `division.complete`; the validator and the re-scan summary count lines missing one. A division of a non-fitting line is a display, not a verdict.
- Terms: one English word per concept (METHODOLOGY §2 glossary): meter = baḥr, foot = taf'īlah, hemistich = shaṭr, sound = سليم, break = kasr, deviation = zihāf. Use the English word; the Arabic once in brackets.
- A shaṭr ending in `00` ends in a taf'īlah with ان/ات (Bu Nasser 6 Nov 2026, rule 4): every library form has an extended (مذال) form `<id>+` (مستفعلن → مستفعلان …); a form and its extended form are one meter. Never add such a sākin to a reading. "Twin" means the short/long foot pair (فعولن ↔ مفاعيلن, فاعلن ↔ فاعلاتن; Asma, 9 Nov 2026), never the extended form.
- The three-foot الهجيني (مستفعلن فاعلن / فاعل مستفعلن, 5c/5d) is a listed form; a matched form always decides the division before the longest-foot preference.
- A poem of fewer than 7 abyat is a قطعة, not a قصيدة. `possible_dous` is raised only when the same rhyme word recurs within 7 abyat of its class; the meaning decides, so it is evidence, not a verdict. عسف is not detectable.
- A flagged (R1/R2/R3/F1) line is never سليم, even if its string equals the reference; it is `review`.
- Report two fit numbers always: strict (v3 only) and with the allowed licences. Never one blended number.
- The two-sākin fold (`/00` inside a word → `/0/`) is applied BEFORE the class reference is chosen; the vote is on `khalili_metrical`, never on the raw string. Strict fit = the raw string equals the reference.
- Among forms sharing one string, primary taf'īlāt win (مستفعلن فاعلاتن فاعلن فعولن مفاعيلن before derived forms); then the longer foot of a pair (فاعلاتن before فاعلن, مفاعيلن before فعولن: Bu Nasser 6 Nov 2026, rule 5; `tafilat_v3.json: prefer_longer`, `tafilat.division_key`), the shorter being the fallback where the longer does not tile; then fewest feet. A listed form and the owner's anchors always win over this order.
- Zihāf (§11.2) is foot-by-foot against the reference and drops a sabab's sākin only: مستفعلن→مفاعلن anywhere, مفاعيلن→مفاعلن in the ḥashw, فاعلاتن→فاعلات, خبب variants in الخبب. Never the watad. A zihāf in the last foot is `review: zihaf_at_end`. A watad shift (مستفعلن ⇄ فاعلاتن) is not a zihāf. Bu Nasser does not agree with this layer (6 Nov 2026); Asma decided (9 Nov 2026): it stays on as the LAST priority (strict, then licence, then deviation; three numbers reported apart), and balancing searches deviation-only lines for a strict or licence fit (`--no-zihaf` for the search). `engine.ZIHAF_LAYER` still switches it; off, the deviation is recorded as `zihaf_candidate` and the line is a kasr candidate. Do not flip the default.
- The اِ prefix (P24): balancing proposes اِ only for a word stem Asma herself writes with اِ in a train/val reading (`balance_poems.PROSTHETIC`); an initial still و takes its own vowel (kasra first). Never prefix a word whose first letter carries its own vowel.

- `config/bayt_exclusions.tsv`: lines Asma excluded from a poem's meter (e.g. an epigraph bayt by another poet) are not scanned; the reading stays.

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
| 18 | `/0//0` whatever the last letter | label فاعلن (فاعلا is removed) |
| 22 | `0/0//0` | R3 flag at symbol 0; status review |
| 23 | `//0/0/0` and `/00` | notation `ب – – –` and `– 0`; `to_khalili` round-trips |
| 24 | three ṣadrs `/0/0//0 /0/0//0 /0//0/0` + `0` | named المسحوب through the extended (مذال) form; last label فاعلاتان |
| 25 | a kasr line and an R3 line in a poem of مستفعلن×3 | both carry `khalili_divided` and `khalili_syllabic` with ` \| ` between every two feet; `division.complete` true; validator silent |
| 26 | `//0/0/0//0/0` and `/0//0/0/0//0` as free divisions | مفاعيلن فعولن and فاعلاتن فاعلن (the longer foot first; the shorter only where the longer does not tile) |
| 19 | three ṣadrs `/0/0//0…`, three `/0/00/0…` (same foot, phonetic `00`) | one reference `/0/0//0…`; all six سليم, three via two_sukun |
| 20 | ref مستفعلن×3, line مفاعلن مستفعلن مستفعلن | سليم, zihaf_used خبن foot 1 |
| 21 | ref مستفعلن×3, line … مفاعلن in the last foot | review zihaf_at_end |
