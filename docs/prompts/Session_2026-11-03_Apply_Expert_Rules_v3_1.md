# Claude Code session prompt: apply the 3 Nov 2026 expert rulings (Expert Rules v3.1) and re-scan DS03

**How to use**
1. Put two files into the repo:
   - `Expert_Rules_v3_Nabati_Prosody.md` (version 3.1) at `docs/inputs/Expert_Rules_v3_Nabati_Prosody.md`
   - Bu Nasser's notes PDF at `docs/inputs/BN_wazn_notes_2026-11-03.pdf`
2. Start a fresh Claude Code session at the repo root and paste everything between the `=====` lines as the first message.
3. Claude Code stops twice: Gate A (docs) and Gate B (engine plan). Reply "go" to continue.

**If you already ran the earlier version of this prompt**, use the follow-up prompt "Upgrade to v3.1" at the end instead.

```
=====================================================================
SESSION PROMPT — START
=====================================================================

# GOAL
Bu Nasser (the project's one domain expert) gave new rulings on
3 Nov 2026 and handed over his course notes. Update the repo so that:

  (1) the rules and guidelines (docs, skills, AGENTS.md) say what
      docs/inputs/Expert_Rules_v3_Nabati_Prosody.md (v3.1) says;
  (2) the deterministic wazn engine scans:
        letter states → Khalīlī "/" "0" string → R1/R2/F1 checks
        → asbāb and awtād (the notes' list) → baḥr templates
      and checks consistency as ṣadr-with-ṣadrs and
      ʿajuz-with-ʿajuz. The 2s/3s, divider rules, group exclusivity
      and Pattern A/B are REMOVED;
  (3) every DS03 shaṭr with an owner (or expert) reading is re-scanned
      and reported for the owner's review.

Phase 1 (MAAI7601) ends late Nov 2026. Keep this lean and in Phase 1
scope.

# BINDING INPUT
docs/inputs/Expert_Rules_v3_Nabati_Prosody.md ("v3", version 3.1).
Read all of it first:
  §0  what changed
  §5  the hard rules
  §6  the asbāb and awtād
  §7  the taf'īlāt
  §8  the baḥr templates
  §11 the algorithm
  §12 the outputs
  §13 the questions for Bu Nasser
  §14 the owner's decisions
Precedence: docs/expert-rulings.md (dated) → v3 → the owner's dialect
rules → NABATI_METERS_GUIDELINE.md → older docs.

# NON-NEGOTIABLES
1. RULE ZERO: owner-written or owner-confirmed fields (above all
   reading / emirati_vocalized / tashkeel) are READ-ONLY. Re-scan
   output goes to NEW files only. Hash every owner field before and
   after each run; abort and report if a single byte changes.
   Compare readings only after normalising both sides (Unicode
   reorders shaddah + haraka).
2. Scan only what is written. Never add a sukūn, vowel, ishbāʿ or
   tanwīn, or re-read a word, to make a line fit. R1/R2/F1 problems
   are FLAGS for the owner, never edits.
3. No new verse anywhere. The ONLY verses that may enter the repo are
   the example verses of Bu Nasser's notes (pp.13–14), as fixtures,
   under source BN-NOTES-2026-11 (owner-approved, 3 Nov 2026) and
   only as described in Step 3b. Elsewhere use «[بيت: corpus_id]».
   Strings of "/" and "0" are not verse and are fine in tests.
4. Emirati Nabati only. No Fuṣḥā meters and no Fuṣḥā taf'īlāt logic.
5. The engine (S1–S10) uses no LLM.
6. Never emit the taf'īlah labels مفاعي or مستف (removed by the
   expert; use فعولن and فاعل). Unit names come only from v3 §6.
7. Remove the 2/3 layer (the expert does not prefer it) from the
   schema, the outputs, the docs and the decision path. This covers
   numeric_2_3 / sounds, the divider rules, group exclusivity and the
   Pattern A/B attribute. Do not rewrite git history: move the old
   2/3 module to legacy/ with a note pointing to ADR-0004. It may be
   used once, only to fill the "previous verdict" column in Step 4,
   if no saved report already holds those verdicts.
8. Standing rules:
     - call the rule set "Expert Rules"; never name the video lecturer
     - spell it "gharadh"
     - no inter-annotator agreement or kappa
     - no external institution names
     - one expert (Bu Nasser)
     - do not decide the open capstone questions

# STEP 0 — ORIENT (no edits)
Read:
  - AGENTS.md, docs/expert-rulings.md, docs/decisions/, RIGHTS.md
  - docs/knowledge/NABATI_METERS_GUIDELINE.md (and
    Emirati_Nabati_Prosody_Complete_Guide.md if present)
  - .agents/skills/nabati-wazn-rhyme-engine/ (SKILL.md,
    references/expert-rules.md, references/dialect-rules.md,
    scripts/)
  - .agents/skills/dialect-normalisation-and-pronunciation/
  - .agents/skills/emirati-poetry-dataset-builder/assets/
    DS03_prosody.schema.json
  - the scanner code under src/, and tests/ including tests/guardrails/
  - data/processed/DS03_readings.xlsx and the DS03 JSONL
  - the last scan report for MIT-0016
  - git log -20
Report in ≤12 bullets:
  - every place the code or docs contradict v3 (file:line), including
    every use of 2/3, divider rules, group exclusivity or Pattern A/B
  - how many DS03 shaṭrs have owner readings and how many have expert
    readings, split by status (draft / confirmed / disputed), and
    which poems
  - whether earlier per-line verdicts are saved anywhere (for the
    "previous verdict" column)
  - anything in v3 that cannot be applied as written

# STEP 1 — RECORD THE RULINGS AND UPDATE THE GUIDELINES (docs only)
a. docs/expert-rulings.md — add an entry "2026-11-03 — Bu Nasser":
     - R1: at most two mutaḥarrik in a row
     - R2: two sākins meet only at the end of a word or the end of a
       shaṭr (owner-confirmed wording, 3 Nov 2026)
     - مفاعي and مستف removed, and the reason
     - consistency: every ṣadr is checked against the poem's ṣadrs and
       every ʿajuz against its ʿajuz; Pattern A/B removed
     - the 2s/3s, divider rules and group exclusivity are dropped (the
       expert does not prefer them); scanning uses the Khalīlī string,
       the asbāb/awtād of the notes and baḥr templates
     - the notes as source BN-NOTES-2026-11, cited by title only (no
       institution name)
   Link the entry to ADR-0004.
b. docs/decisions/ADR-0004-khalili-asbab-template-scanning.md. Use the
   next free number; check it first. Cover:
     - Context: the 30 Oct MIT-0016 result and the 3 Nov meeting
     - Decision
     - Consequences:
         - the 2/3 layer and Pattern A/B are removed
         - DS03-v3 (v3 §12)
         - المنكوس is identified by its rhyme structure
         - bayt_form gains mathlouth / marbou
         - the midterm and final report must state the method change
           and cite the 3 Nov 2026 ruling. v3.1 is close to the
           submitted proposal's Khalīlī encoding and its alignment to
           the poem's own reference, with taf'īlāt and baḥr naming
           added on top.
     - Alternatives considered
c. docs/knowledge/EXPERT_RULES_v3.md ← an unchanged copy of the input
   file.
d. RIGHTS.md — register source BN-NOTES-2026-11:
     - title «قضايا الوزن في الشعر النبطي»
     - author Bu Nasser
     - received 3 Nov 2026
     - uses approved by the owner on 3 Nov 2026: research, and the
       example verses as test fixtures; non-commercial
   Leave any other rights fields as TODO(owner).
e. docs/knowledge/NABATI_METERS_GUIDELINE.md — reconcile IN PLACE:
     - add a header line: "Where this conflicts with
       EXPERT_RULES_v3.md (3 Nov 2026), v3 wins."
     - remove the 2/3 sections, the divider rules and Pattern A/B
     - fix every conflict listed in v3 §0 and §8.4
     - re-check every baḥr template against R1/R2 and the §7 labels
       (no مفاعي/مستف; الخبب = فعْلن /0/0, never فَعِلن)
     - add a changelog entry
     - do not rewrite parts that do not conflict
f. nabati-wazn-rhyme-engine:
     - references/expert-rules.md: replace with a pointer to v3 plus
       a summary of v3 §4–§8 and §11
     - SKILL.md Gotchas: add
         - R1/R2/F1 are hard checks on the Khalīlī string (flags,
           never edits)
         - unit names come only from v3 §6; //00 is "وتد مجموع +
           ساكن" (no invented name)
         - the label comes from the matched template (//0//0 = مفاعِلن
           in الهلالي, مُتَفْعِلن elsewhere)
         - consistency is ṣadr-with-ṣadrs, ʿajuz-with-ʿajuz; never
           Pattern A/B
         - shared templates (v3 §8.3) are decided by rhyme structure
           and bayt form
         - a ṣadr-ending mismatch in a مهملة poem is not a qāfiya kasr
         - the last-slot variants allowed are only the listed ones
     - delete every 2/3, divider-rule, group and Pattern A/B Gotcha
g. dialect-normalisation-and-pronunciation/SKILL.md: bring it in line
   with the project copy (the owner updated it on 3 Nov 2026):
     - status: the 2/3 layer is dropped project-wide, and the skill
       stops at letter states
     - Gotcha: R1/R2/F1 flags are not edits; prune candidates only
       when there is no confirmed reading
     - Gotcha: the notes' example verses are L0 book text, and the
       owner writes their L3 reading
h. docs/glossary.md — add:
     الناعشة، القارعة/الجارعة، المشد/المبدأ/المنشا، القفل/التطبيق،
     الطَّرْق، الطاروق/الطواريق، سبب خفيف، سبب ثقيل، وتد مجموع،
     وتد مفروق، السبب المذال، فاصلة صغرى/كبرى، مثلوث، مربوع، مهملة،
     مضمومة/ملمومة، دوس القافية، عسف القافية، قطعة
   Remove the 2/3 entries, or mark them as historical.
i. AGENTS.md (keep it ≤150 lines):
     - rewrite the binding domain rule as the v3.1 pipeline in one
       paragraph
     - remove every 2/3 and Pattern A/B wording
     - mark as resolved the TODO(expert) items on al-Ṭarooq and on
       shadd/qafl/qāriʿa (v3 §2)
   If docs/prompts/ holds the master prompt, replace it with the
   owner's v2.6.
GATE A — show a short diff summary of Step 1. Wait for "go".

# STEP 2 — PLAN THE ENGINE REWORK (no code yet)
Present the module plan, the test list, the schema diff (DS03-v2 →
DS03-v3, v3 §12) and which current tests will fail. Proposed modules:
  - letter_states   unchanged logic. Confirm that unmarked letters
                    branch on reading.source, and that shaddah and
                    tanwīn expand per v3 §4.
  - khalili         letter states → "/0" string + per-symbol map
                    (word idx, L3 offset, L0 offset).
  - phonotactics    R1, R2, F1 → rule_flags (v3 §5). Expose it as a
                    function the dialect skill can call for candidate
                    pruning.
  - units           template-guided parse into the v3 §6 units only,
                    plus extra_sakin for //00. Validation-only:
                    sabab_thaqil, watad_mafruq, fasila_*.
  - tafilat         the v3 §7 tables as data (YAML/JSON): basic and
                    derived forms, the removed forms, the same-rhythm
                    pairs, and the label policy.
  - bahr_library    the v3 §8.2 forms, plus the guideline buḥūr after
                    the §8.4 re-check. Each form has: form_id, bahr,
                    tarooq, meter_category, bayt_form and
                    rhyme_structure constraints.
  - consistency     classes and references (v3 §11 S5): ṣadr, ʿajuz,
                    line (mashṭūr) or part_n; mode string per class;
                    the tie rules.
  - match           baḥr naming from the class references (v3 §11
                    S6), the §8.3 tie-breaks, custom-pattern fallback.
  - kasr            each line vs its class reference: symbol
                    alignment → L0 char spans. Test single-letter
                    print/OCR fixes → خطأ طباعي candidate (logged,
                    never applied).
  - qafiya          detect rhyme_structure; checks per v3 §9.2;
                    possible_dous evidence.
  - legacy/         the old 2/3 module, moved, unused by the engine.
Tests:
  - every §7 taf'īlah maps to its Khalīlī key and its §6 units;
    مفاعي and مستف are rejected; the same-rhythm pairs are reported
  - word fixtures from the notes:
      - يا حبيبي → /0//0/0
      - فاتْ → /00 (sabab_mudhal)
      - the p.12 phonetic-writing word pairs as letter-state cases
  - R1/R2 on symbol strings, with word boundaries:
      - "///" fails
      - mid-word "00" fails
      - cross-word "0|0" fails
      - word-final and shaṭr-final "00" pass
  - every §8.2 form expands to the Khalīlī string printed in v3
  - consistency:
      - a poem whose ṣadrs all share one string and whose ʿajuz all
        share another (different) string → all lines سليم, no pattern
        field
      - one ṣadr off its class reference → kasr in that ṣadr only
  - shared-template tie-breaks:
      - الهلالي vs المنكوس by rhyme structure
      - التغرودة vs الحدا vs الونّة by bayt form
  - the v3 §11 worked example: the deviation is found at symbol
    index 12
  - Rule zero: owner-field hashes are identical before and after a
    full run
  - ds03_schema_and_rules updated per v3 §12 (no numeric_2_3, no
    pattern field)
GATE B — wait for "go".

# STEP 3 — IMPLEMENT AND TEST
a. Implement the plan. Run the full test suite. Keep or add the make
   targets `make scan POEM=<id>` and `make rescan-ds03`.
b. Fixtures from the notes (source BN-NOTES-2026-11):
     1. The PDF text layer scrambles Arabic. Render pp.13–14 to images
        and transcribe each example verse exactly as printed into
        tests/fixtures/bn_notes_examples.jsonl.
          - Keep Bu Nasser's marks; keep tatweel in raw text only.
          - Never add, remove or "fix" a mark.
          - Fields: source_id, page, bahr_as_named, bayt_form,
            bayt_no, position, raw_text (L0), reading (empty, for the
            owner), status = draft.
     2. Also write tests/fixtures/bn_notes_examples_check.xlsx: one
        row per shaṭr, with the page image crop next to your
        transcription, so the owner can check it quickly.
     3. These are L0 book text, not readings. The owner writes each
        L3 reading herself, keeping every mark he wrote.
     4. Tests use a row only when status = confirmed. A confirmed
        fixture that does not match its named baḥr is reported as a
        finding for Bu Nasser, never "fixed" by tuning the engine.

# STEP 4 — RE-SCAN THE OWNER'S DRAFTED READINGS IN DS03
Scope: every shaṭr with a reading where source = owner (any status) or
source = expert. Skip llm_draft and model readings unless the owner
asks.
Before and after: hash the owner fields; abort on any difference. Do
not edit DS03_readings.xlsx and do not mark anything confirmed.

Write to data/reports/rescan_2026-11-03/:
  - rescan.jsonl: one line per shaṭr (DS03-v3 fields).
  - poems.jsonl: one line per poem summary.
  - DS03_rescan_review_2026-11-03.xlsx: the owner's review workbook.
    Arabic-first, sheets right-to-left, frozen header row, filters.
      Sheet «ملخص القصائد», one row per poem:
        poem_id | عدد الأبيات | شكل البيت | البحر |
        طاروق الصدور | طاروق الأعجاز | مرجع الصدور (/0) |
        مرجع الأعجاز (/0) | بنية القافية |
        الصدور السليمة/المجموع | الأعجاز السليمة/المجموع |
        السليم/المجموع (الطريقة السابقة) | أشطر تغيّر حكمها
      Sheet «الأشطر», one row per shaṭr:
        poem_id | hemistich_id | الموقع (صدر/عجز/مشطور/جزء) |
        القراءة (copied, read-only) | المصدر/الحالة | الرموز (/0) |
        الأسباب والأوتاد | التفاعيل | التنبيهات (R1/R2/F1) |
        حكم الوزن | حكم القافية | موضع الكسر (L0 text with the span
        marked) | الحكم السابق | تغيّر؟ | ملاحظة أسماء (empty)
      Sheet «للمراجعة»: only lines with rule flags, review status or
        a changed verdict, sorted by poem and line.
      Sheet «أسئلة للخبير»: v3 §13, plus any new questions from the
        re-scan (plain Arabic, poem and line ids, no verse text).
  - summary.md (English):
      - counts and the per-poem table
      - R1/R2/F1 flag counts
      - the most frequent deviation patterns (as /0 strings)
      - MIT-0016: old result (Pattern A, المسحوب, 9/28 fit) vs new
        (per-class references, ṣadr fit and ʿajuz fit)
      - what changed because of (a) per-class consistency instead of
        Pattern A/B, (b) the derived taf'īlāt (e.g. /0/0/0 = مستفعلْ
        now parses), (c) R1/R2 flags, (d) rhyme structure and bayt
        form
Open the xlsx after writing it and check that it renders: RTL,
Arabic text intact, no formula errors.

# STEP 5 — EVALS AND LOG
Add one eval case per new Gotcha. Re-run the evals for the wazn engine
and the dialect skill, and report pass/fail. Append the session to
docs/ai-use-log.md: date, tool/model, purpose, accepted outputs, how
they were verified.

# STEP 6 — FINAL REPORT
  - files created or changed
  - tests passed / failed
  - re-scan headline numbers and the review workbook path
  - the lines that need the owner's reading check
  - the fixtures waiting for the owner's check
  - the plain-Arabic brief for Bu Nasser (v3 §13 + new questions)
  - any rule that exists only in prose (no test enforces it)
  - the next 3 actions before 30 Nov 2026

# DEFINITION OF DONE
[ ] 3 Nov rulings logged; ADR-0004 drafted; v3 copied to
    docs/knowledge/; BN-NOTES-2026-11 registered in RIGHTS.md
[ ] NABATI_METERS_GUIDELINE.md reconciled; skills, glossary and
    AGENTS.md updated; no 2/3 or Pattern A/B left in docs or skills
[ ] khalili, phonotactics, units, tafilat, bahr_library, consistency,
    match, kasr and qafiya implemented and tested; the 2/3 module is
    in legacy/ and unused
[ ] ds03_schema_and_rules enforces DS03-v3, R1/R2, labels, units, and
    rejects numeric_2_3 and pattern
[ ] Rule-zero hash check passes; DS03_readings.xlsx untouched
[ ] notes fixtures transcribed as drafts, with the check workbook
[ ] rescan_2026-11-03/ written: jsonl, review xlsx (checked), summary
[ ] evals run; ai-use-log updated; Arabic brief produced
[ ] zero new verses, zero invented rules, no مفاعي/مستف labels

=====================================================================
SESSION PROMPT — END
=====================================================================
```

---

## Follow-up prompts

**Upgrade to v3.1 (only if you already ran the earlier version of this prompt)**
```
docs/inputs/Expert_Rules_v3_Nabati_Prosody.md is now version 3.1.
Read its "Changes in 3.1". Then:
  - replace docs/knowledge/EXPERT_RULES_v3.md with it
  - add the consistency ruling and the 2/3 removal to the 3 Nov entry
    in docs/expert-rulings.md, and update ADR-0004
  - remove Pattern A/B and every 2/3 field, view, doc line and Gotcha;
    move the 2/3 module to legacy/
  - add the consistency module (ṣadr-with-ṣadrs, ʿajuz-with-ʿajuz,
    v3 §11 S5–S7), the §6 unit names (no invented name for //00) and
    the updated tests
  - register BN-NOTES-2026-11 in RIGHTS.md and do Step 3b of the
    session prompt (fixtures as drafts for my check)
  - re-run `make rescan-ds03` and regenerate the review workbook
Gate before code changes, as before. Rule zero applies.
```

**When Bu Nasser answers a §13 question**
```
Bu Nasser answered v3 §13 Q<n> on <date>: <answer in his words>.
Add it to docs/expert-rulings.md. Update EXPERT_RULES_v3.md (bump the
minor version, add a changelog entry), the affected data tables
(tafilat / bahr_library), tests and skill Gotchas. Remove the
TODO(expert). Re-run `make rescan-ds03` and report only the lines
whose verdict changed.
```

**After you check the notes fixtures**
```
I checked tests/fixtures/bn_notes_examples_check.xlsx and wrote the L3
readings. Mark the rows I approved as confirmed (copy my readings
byte-for-byte), run the baḥr-identification tests on them, and list
any fixture that does not match its named baḥr as a question for
Bu Nasser. Do not tune the engine to make them pass.
```

**After you review the re-scan workbook**
```
I reviewed data/reports/rescan_2026-11-03/DS03_rescan_review_2026-11-03.xlsx.
My notes are in column «ملاحظة أسماء». For each note:
  - "قراءتي صحيحة": keep my reading; the engine verdict stands.
  - a corrected reading: I will type it myself in DS03_readings.xlsx.
    Do NOT apply it.
  - a question for Bu Nasser: add it to the expert brief.
Summarise the notes by type and list the lines I must re-type.
```
