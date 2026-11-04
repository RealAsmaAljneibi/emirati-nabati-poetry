# METHODOLOGY — Emirati Nabati prosody, pronunciation and DS03

**The one file to read.** It merges Expert Rules v3.1, the owner's dialect rules and general patterns, the dated rulings, the DS03 data design and what still applies in the book study and the older guides. Each rule appears once with a source tag.

**Tags:** `[BN-N p.X]` Bu Nasser's course notes (source BN-NOTES-2026-11, text in `BN_NOTES_2026-11_nabati_wazn.md`) · `[BN-R date]` his rulings at the meeting · `[OWN date]` the owner's rulings · `[S1:line]` the book study of Sheikh Zayed's verse (`docs/archive/Nabati_Rules_from_Books.md`) · `[MAJ p.X]` the Al-Majidi edition · `[ADR-n]` decision records.

**Precedence:** 1. dated rulings in `docs/expert-rulings.md` (newest first; the log wins on conflict) → 2. this file → 3. `EXPERT_RULES_v3.md` (v3.2) and the BN notes (references) → 4. the archive. Where the owner has ruled on a point of the book study, the owner's ruling stands.

**Not here, by design:** the 2s and 3s, the divider rules, group exclusivity and Pattern A/B were dropped on 3 Nov 2026 `[BN-R 3 Nov 2026]` (ADR-0007). The old guides are in `docs/archive/` for history only.

---

## 1. Scope and standing rules
- Emirati Nabati poetry only; no Fuṣḥā meters or taf'īlāt logic. Emirati poets only (others go to the Khaleeji database); no poem is ever deleted `[OWN 31 Oct]` (the four duplicate printings deleted on 31 Oct were the owner's explicit exception).
- **Rule zero.** Owner-written or owner-confirmed fields (above all `reading`, `emirati_vocalized`, tashkeel) are read-only for every agent, script and model. Output goes to new files; fields are hashed before and after a run. Readings are compared only after Unicode normalisation `[OWN 2 Nov]`.
- Hand transcription has priority: nothing typed is overwritten, reformatted or "fixed"; disagreements are listed `[OWN 31 Oct]`. Model drafts are never gold `[ADR-0003]`.
- `original_text` is the book's text and changes only through `pipeline/text_fixes.py` and `config/text_corrections.tsv` `[OWN 30 Oct, 31 Oct]`. The corpus keeps the book spelling; `reading` uses the pronunciation spelling.
- **Scan only what is written.** The engine never adds a sukūn, vowel, ishbāʿ or tanwīn and never re-reads a word to make a line fit `[OWN 30 Oct, BN-R 3 Nov]`. No ziḥāf allowance is invented.
- Rights: book and extracted text are never committed; `data/` is git-ignored (`RIGHTS.md`). Back up to `data/backup/` before writing. Excel is the editing surface; refuse to write when its lock file `~$<name>.xlsx` exists.
- The engine uses no LLM. The LLM baseline runs separately with no access to the owner's lexicon; the datasheet says test gold was produced by correcting drafts `[OWN 31 Oct]`.
- No Nabati verse in code, tests, docs or examples: refer to a line by id «[بيت: corpus_id]» or «[بيت: BN-N p.X]». The only exception is the notes' example verses as fixtures `[OWN 3 Nov]`. Strings of `/` and `0` are not verse.
- Name the rule set "Expert Rules"; never name the video lecturer. Write "gharadh". No inter-annotator agreement or kappa. One expert (Bu Nasser). Do not decide the open capstone questions.

## 2. Terms
- **Bayt** = ṣadr (الصدر / الشد) + ʿajuz (العجز / القفل) `[MAJ p.17, BN-N p.5]`; **mashṭūr** = one shaṭr is a full bayt (التغرودة) `[BN-N p.14]`; **مثلوث** = three parts, **مربوع** = four `[BN-N p.5, p.13; S1:1683]`. The الونّة bayt is often مثلوث.
- **Rhyme names:** the ṣadr rhyme is الناعشة, the ʿajuz rhyme القارعة / الجارعة `[BN-N p.6]`. Rhyme letters: الروي (most important), الوصل، الخروج، الردف، التأسيس، الدخيل `[BN-N pp.5–6]`.
- **Categories:** صافية (one repeated taf'īlah: الهزج، الرجز، الرمل، المتقارب، المتدارك) and مختلطة (الهلالي، الصخري، المسحوب، الهجيني، المديد، الممتد) `[BN-N p.10]`. The list of buḥūr is open (one source counts 11 buḥūr with 119 ṭawāreeq, another over 150); a consistent custom pattern is valid `[BN-N p.10]`. Field `meter_category ∈ {safi, mukhtalit}`, computed from the template.
- **Baḥr / wazn / laḥn:** a baḥr or wazn is a fixed rhythm structure; a laḥn or ṭārūq is a performance form. A change of melody is not a change of meter `[Guide 2.1]`. Derived weights (المسحوب، الصخري، اللعبوني، الخبب، الهلالي) are called buḥūr by poets `[Guide 2.1]`.
- **Completeness:** تام; مجزوء (last template dropped from each hemistich); مشطور (the ʿajuz absent); منهوك (theoretical, no Nabati attestation) `[Guide 2.2]`.
- **Style period:** Al-Majidi presents equal hemistichs, one wazn and one rhyme; Zayed's 20th-century practice allows unequal hemistichs and more flexibility `[MAJ p.25; S1:2863]`. Never reject a bayt because its halves differ in length `[S1:2863]`.

## 3. The text layers and the owner's dialect rules
Four layers, never merged `[ADR-0003]`: L0 `raw_book_text` (the book); L1/L2 normalised spelling; L3 `reading` (what is pronounced, with marks). The wazn engine starts at L3. The dialect skill owns L0→L3.

**How `reading` is marked** `[OWN 29–31 Oct, reading-marking.md]` — these are rules:
1. Write what is pronounced, including letters pronounced but not written.
2. Mark every pronounced consonant (fatḥa, ḍamma, kasra or sukūn). A doubled letter is written twice, the first with sukūn, the second with its vowel (no shadda mark; older lines with a shadda stay and the training export splits them). Tanwīn is written as a nūn with sukūn where pronounced.
3. ا و ي are sākin by default; a sukūn on them is optional and never flagged.
4. Hamzat al-waṣl is written only where pronounced (e.g. before a sun-letter lām).
5. ى stays ى as printed and is a sākin madd letter.
6. Names keep quotation marks; the aligner ignores them.
7. Spaces follow connected speech (the lām of the article may join the previous word).
8. The added -n is written where pronounced.
9. No tatweel, hyphens, Latin letters or digits.
10. The last letter of a word is sākin by default; unmarked or with sukūn are both correct.
11. A line never starts with a sākin: write اِ before it.
- An **unmarked letter** in an owner reading is silent (not pronounced) and is recorded; in a full Bu Nasser reading it is sākin. madd letters after a short vowel stay madd `[OWN 30 Oct ruling 1; BN notes]`. Bu Nasser writes a ḥarakah only where pronunciation could be confused; his text is a partial reading, kept in `reading_expert`; the owner completed the lines (permission from Bu Nasser, 2 Nov) and the completed lines are owner-corrected and confirmed `[OWN 2 Nov]`.
- **Connected-speech rules used for drafting** `[OWN 31 Oct]`: a sun-letter lām is not pronounced and the sun letter is doubled, the first copy joining the previous word; a moon-letter lām stays sākin and joins the previous word; a word-final alif that is not pronounced is dropped; a long vowel at a word end drops before a sākin at the start of the next word; a hidden alif is written. و and ف are joined to the next word (the owner joins و 96% of the time); other particles stay apart unless the owner's lines show otherwise. Unsure marks are never left unmarked: write the best guess and list it.
- The owner's typed lines win over these rules where they differ.

**General patterns (tendencies, never rules; breaking them is expected; no checker flags them)** `[OWN 2–3 Nov]`:
| # | Pattern | How often |
|---|---|---|
| P1 | على before a sun-letter article: the article is not pronounced, the sun letter is written twice | 7 of 8 |
| P2 | ة before a moon-letter article: joined (تِلْ) or split; both occur | 5 of 11 joined |
| P3 | doubled letter written twice | always after 31 Oct |
| P4 | tanwīn written as ن | 119 of 132 |
| P5 | silent hamzat al-waṣl not written | ~500 alefs |
| P6 | ة mostly pronounced ه; ت where pronounced so | mixed |
| P7 | some verbs take a pronounced waṣl prefix | 4 lines |
| P8 | unwritten alif is written (هاذا) | 16 of 17 |
| P9 | if one rhyme word ends in a madd letter, the poem's rhyme likely does | 110 of 110 poem-halves of 4+ lines |
| P10 | dialect consonants are not respelled (ق ك ج) | 2 exceptions |
| P11 | suffix ك after a consonant: kasra before it | 96 / 78 sukūn / 7 fatḥa |
| P12 | verb prefixes ي ت mostly kasra; ن mixed | ي 126/81; ت 74/58; ن 35/42 |
| P13 | verbs in ـيت: kasra before the ي | 29 of 38 |
| P14 | pronoun ه mostly after a fatḥa | 451 / 85 / 47 |
| P15 | في is فِيْ; before an article فِلْ, sometimes فِ | 71 / 18 / 12 |
| P16 | the article's lām moves to the end of the word before | 130 times |
| P17 | ما stays مَاْ | 88 / 6 |
| P18 | و and ف join the next word | 96% |
| P19 | a line never starts with a sākin | always |

**Six Emirati ambiguities of the printed book** (a word's reading depends on the poem; the owner's reading decides, the engine never chooses) `[Guide 4.1, kept]`: (1) the C1aC2C3 pattern as a held cluster or with an epenthetic vowel; (2) guttural second consonant (bedouin / coastal); (3) unwritten Nabati tanwīn; (4) multi-length pronouns and particles (اللي، انا، انت، لي/بي/في); (5) cross-word waṣl and the shortening of a long vowel before a sākin (the owner's madd-shortening rule: يا الشوق → يَشْشَوق); (6) superheavy `/00` syllables mid-line and at a pause.
Dialect lexicon: prolonged vowels, hā' al-sakt (هوه/انته), negation variants (ماهوب/هوب/مب/مهب) `[S1:2620–2629]`; ض is pronounced ظ `[S1:1505]`; rhyme and meter generate word variants (a word's form depends on its position) `[S1:1737]`. Poem-wide consistency of a word's reading is the owner's decision; unless the meter forces otherwise, a word is read the same way across a poem `[Guide 5.1]`.

## 4. Letter states → the Khalīlī string `[BN-N p.11]`
| In the reading | State | Symbols |
|---|---|---|
| letter + fatḥa/kasra/ḍamma | mutaḥarrik | `/` |
| letter + sukūn | sākin | `0` |
| ا / و / ي as madd after its short vowel | madd | `0` |
| shaddah | sākin + mutaḥarrik | `0/` |
| tanwīn, or the nūn written for it | mutaḥarrik + nūn sākin | `/0` |
| hamzat al-waṣl, sun-letter lām, other silent letters | silent | none |
| unmarked letter in an **owner** reading | silent | none |
| unmarked consonant in a full **Bu Nasser** reading | sākin | `0` |
| letter added by phonetic writing (ishbāʿ ي …) | as marked | `/` or `0` |
Examples: يا حبيبي → `/0//0/0`; فاتْ → `/00`. The second way in the notes (syllables, long/short) is for display only `[BN-N p.11]`. Every symbol keeps a pointer to its word index, its L3 offset and its L0 offset `[BN-R]`.

## 5. Hard checks `[BN-R 3 Nov 2026]`
- **R1.** At most two moving letters in a row: `///` never occurs in a shaṭr, counted across word boundaries. So الفاصلة الصغرى and الكبرى do not occur, and السبب الثقيل `//` appears only as the start of a وتد مجموع.
- **R2.** Two sākins meet only at the end of a word or the end of a shaṭr (wording confirmed by the owner, 3 Nov). Every `00` (madd included) must have both symbols in one word with the second as that word's last pronounced letter, or the second as the shaṭr's last symbol. Across words they never meet; there the madd-shortening rule applies.
- **F1.** A shaṭr ending on a moving letter is flagged. Ishbāʿ is written in phonetic writing (به → بهي), never added by the engine.
- **What a violation means:** a flag `{rule, symbol_span, L0_span}` for the owner; the reading is never changed; `status = review`; no line with an open flag is سليم. Once the reading is confirmed, the template check reports كسر on its own.

## 6. Units, asbāb and awtād `[BN-N p.11]`
The only unit names: سبب خفيف `/0` · سبب ثقيل `//` (only as the start of a وتد مجموع) · وتد مجموع `//0` · وتد مفروق `/0/` (validation only) · فاصلة صغرى `///0` and كبرى `////0` (do not occur, R1) · السبب المذال `/00` (فاتْ; only at the end of a word or shaṭr, R2). `//00` is "وتد مجموع + ساكن" (`extra_sakin`); no name is invented for it.

## 7. Taf'īlāt `[BN-N p.11]`
- **Six basic:** مُسْتَفْعِلُنْ `/0/0//0` · فَاعِلَاتُنْ `/0//0/0` · فَاعِلُنْ `/0//0` · فَعُولُنْ `//0/0` · مَفَاعِيلُنْ `//0/0/0` · مَفْعُولَاتْ `/0/0/00`.
- **Derived:** مستفعلْ `/0/0/0` · مُتَفْعِلُن `//0//0` (written مفاعِلن in الهلالي) · مستفعْ `/0/00` · فاعلْ `/0/0` · فِعِلْ `//0` · مستفعلان `/0/0//00` · فاعلا `/0//0` · مفاعيلان `//0/0/00` · فاعلان `/0//00` · فاعِلاتان `/0//0/00` · فعولْ `//00` · فعولات `//0/00` · فعْلان `/0/00` · فاعْ `/00` · فا `/0`.
- **Removed `[BN-R 3 Nov]`:** مفاعي (use فعولن) and مستف (use فاعل): same rhythm, introduced only to tidy the written taf'īlāt. Never emitted; the validator rejects them.
- **Label policy** `[OWN 3 Nov, night]`: no taf'īlah is dropped. Identity for matching is the Khalīlī string; the label is display only. Same-rhythm forms are separate and the label follows the tashkeel: فاعلن ends in nūn sākin, فاعلا is pronounced fāʿilā (ends in a madd alif); مستفعْ `/0/00` vs فعْلان (alif + nūn). If the reading does not decide it, the label comes from the matched baḥr template (`//0//0` = مفاعِلن in الهلالي, مُتَفْعِلن elsewhere), then the basic form, then the first form listed in the notes.
- **Alterations** `[Guide 2.3]`: حذف (drop the final `/0`: مفاعيلن → فعولن, الهزج → الصخري; فاعلاتن → فاعلن, الرمل → اللعبوني); طي + تذييل (السريع → المسحوب); قبض (مفاعيلن → مفاعلن, الطويل → الهلالي); قطع (فاعلن → فعْلن `/0/0`, المتدارك → الخبب; never فَعِلن `///0`, forbidden by R1).

## 8. The baḥr library
**Named buḥūr, taf'īlāt per shaṭr** `[BN-N pp.13–14]` (all pass R1/R2):
| # | Baḥr / ṭārūq | Taf'īlāt | Khalīlī |
|---|---|---|---|
| 1a | الهلالي (تام) | فعولن مفاعيلن فعولن مفاعيلن | `//0/0 //0/0/0 //0/0 //0/0/0` |
| 1b | الهلالي (الشائع) | فعولن مفاعيلن فعولن مفاعِلن | `//0/0 //0/0/0 //0/0 //0//0` |
| 2 | المنكوس | = 1a, with two rhymes (مضمومة) | same as 1a |
| 3 | المسحوب | مستفعلن مستفعلن فاعلاتن | `/0/0//0 /0/0//0 /0//0/0` |
| 4 | الصخري | مفاعيلن مفاعيلن فعولن | `//0/0/0 //0/0/0 //0/0` |
| 5a | الهجيني الطويل (تام) | مستفعلن فاعلن مستفعلن فاعلن | `/0/0//0 /0//0 /0/0//0 /0//0` |
| 5b | الهجيني الطويل (الشائع) | … فاعل | last فاعلن cut to `/0/0` |
| 6 | الونّة (طاروق الهوبال) | مستفعلن مستفعل | `/0/0//0 /0/0/0` |
| 7a | الردح الممدود | مستفعلن مستفعلن فا | `/0/0//0 /0/0//0 /0` |
| 7b | الردح الممدود | مستفعلن مستفعلن فاع | `/0/0//0 /0/0//0 /00` |
| 7c | الردح الواقف | فاعلاتن فاعلاتن فا | `/0//0/0 /0//0/0 /0` |
| 8a | التغرودة (تامة) | مستفعلن مستفعلن | `/0/0//0 /0/0//0` |
| 8b | التغرودة (الشائعة) | مستفعلن مستفعل | `/0/0//0 /0/0/0` |
| 9 | الحدا | مستفعلن مستفعلن | same as 8a |
| 10 | اللعبوني | فاعلاتن فاعلاتن فاعلن | `/0//0/0 /0//0/0 /0//0` |
| 11 | الشيباني / اللويحاني | مفاعيلن ×3 | `//0/0/0` ×3 |
(The ×4 shape of الشيباني in the older guide is replaced by ×3 `[BN-N p.14, BN-R]`.) Last-slot variants are allowed only where the baḥr lists them (1b, 5b, 7a–c, 8b) (open, §13 Q4).
**Shared templates**: الهلالي التام = المنكوس (decided by rhyme structure: مضمومة → المنكوس, مهملة → الهلالي); التغرودة التامة = الحدا (bayt form + rhyme; default: report both); التغرودة الشائعة = الونّة (مثلوث → الونّة; mashṭūr with one rawī → التغرودة). الردح (فا) is a prefix of المسحوب, so a shaṭr missing its last sabab looks like الردح: poem-level consistency decides `[BN-N pp.13–14, v3 §8.3]`.
**Other buḥūr kept from the older guide** (templates converted to Khalīlī and re-checked against R1/R2 and the §7 labels): الرجز (الحدا) ×3 مستفعلن · البسيط (الهجيني) · السريع · المجتث · الرمل · المديد · المضطرد · المتدارك · الممتد · الهزج · المستطيل · المتقارب · الطويل (المنكوس) · الخبب (فعْلن ×4 `/0/0`) · الهجيني القصير · مجزوء المديد. The three innovated mechanisms (زيادة ظاهرة، تحريف داخلي، دمج بحرين) exit the five circles; their strings are in `NABATI_METERS_GUIDELINE.md` §3.5 (archive). A pure baḥr is generated as one basic taf'īlah repeated n times, n from the poem.
**Book meters** (outside v3) `[S1:2643, S1:2722]`: الردح (مستفعلن مستفعلن فا/فاع) is in v3 rows 7a–b. **السجع** (فاعلاتن فاعلاتن فاع, also "ونة الردح" / "ردح واقف") is `/0//0/0 /0//0/0 /00` and is allowed (§11). الونة (S1:2665) and السامر (S1:~2750, فاعلاتن ×6) duplicate or extend existing shapes and add no row. Khalilian analogues (الردح≈السريع، الصخري≈الوافر، الهلالي≈الطويل) are a secondary field only `[S1:2643–2872]`; the resemblance is partial.

## 9. The scan and the verdicts (deterministic; no LLM) `[BN-R, v3 §11]`
- **S0 inputs.** Readings ranked expert > owner > model > llm_draft, then confirmed > draft > disputed; L0 text and offset map; bayt order, `bayt_form`, `group_id`.
- **S1–S2.** Letter states → Khalīlī string with the symbol map and word boundaries. **S3.** R1/R2/F1 as flags. **S4.** The template library of §7–§8.
- **S5 consistency.** The classes are ṣadr and ʿajuz; a mashṭūr poem is one class; مثلوث/مربوع: one class per part position (extension, open Q7). Every ṣadr is compared with the poem's other ṣadrs, every ʿajuz with its ʿajuz `[BN-R 3 Nov]`. A class's reference is the most frequent Khalīlī string among its lines with no open flag; ties go to a listed form, then to an expert reading, else both are reported and `status = review`.
- **S6 naming.** Both references in forms of one baḥr → that baḥr (ṭārūq per class); shared templates by §8; different or one-sided matches → `review`; neither matches → a custom pattern (نمط خاص), parsed with §7 and reported with the nearest named form. A consistent custom pattern is valid.
- **S7 line verdict.** Equal to the class reference → **سليم**. Fits through an allowed licence (§11) → **سليم** with `licences_used`. A different form of the same baḥr → `review: tarooq_mix` (not a kasr until ruled). Anything else → **كسر** candidate: the symbols are aligned to the reference and the differing ones mapped to L0 character spans. A one-letter print/OCR fix that makes it fit → خطأ طباعي candidate, logged and never applied. Open flags or unresolved readings → abstain (`review`). A departing line may be the owner's tashkeel; she reviews it `[OWN 30 Oct]`.
- **S8.** Parse with the matched template into units (§6) and labels (§7). **S9.** Qāfiya (§10). **S10.** Poem summary: baḥr and ṭārūq per class, category, `bayt_form`, `rhyme_structure`, the references, fit counts per class, flags.
- **Two headline numbers** are always reported: strict fit (v3 only) and fit with the allowed licences.

## 10. Qāfiya
- **Rhyme letters** (§2). Phase 1 checks the rawī and the rhyme tail; the other five letters are capstone `[BN-N pp.5–6]`.
- **Rhyme structure** (poem-level `rhyme_structure`) `[BN-N p.6, p.14]`: `muhmala` (only the qāriʿa binds; ṣadr endings free; a ṣadr mismatch is not a qāfiya kasr); `madmouma` (المضمومة/الملمومة: one rhyme for all ṣadrs and one for all ʿajuz); `taghrouda` (every shaṭr end on one rawī); mathlūth/marbūʿ: report, do not judge (Q7). The Emirati qaṣīda began مضمومة; مهملة is rare. The ṣadr rhyme is kept strictly, the ʿajuz rhyme carries the licence `[S1:1500, S1:1637]`. Equal-hemistich, one-rhyme qaṣīdas also occur `[MAJ p.25]`.
- **Definition and phonetics.** The rhyme runs from the last sukūn to the previous one with the vowel before it, computed on the dialectal pronunciation, not on the spelling `[S1:1468]`. Rhyme is phonetic, not grammatical; iqwāʾ and isrāf are not faults; no i'rāb check `[S1:1729]`. Matching needs a dialect-aware letter table (ض/ظ first, س/ص, ن/م) `[S1:1505]`. The poet keeps the rawī; a change is a flag, not an error `[S1:1525]`.
- **Types and features** (stored per hemistich): rawī state muqayyad/mutlaq, radf letter, pre-rawī vowel (sinād), rhyme extension (yā' al-ishbāʿ, alif al-iṭlāq), ibdāl, mutamakkina or not, muṣarraʿa `[S1:1560–1600; MAJ pp.222–289]`. A change of these features between lines may signal a topic shift (tawāfuq al-bunya: a hypothesis to test, not a label) `[S1:1575]`.
- **Rhyme flaws are evidence for a human.** دوس القافية (الإيطاء): the same rhyme word with the same meaning in two or more abyat; most allow it after the 7th bayt or when the meaning differs; the engine flags `possible_dous` when the same rhyme-word string recurs within 7 abyat. عسف القافية: not machine-detectable in Phase 1 `[BN-N pp.5–6]`.
- **Editors' tests:** a line broken in meter or with a different rhyme may be an intrusion or a scribal error `[MAJ pp.293–296]`; the same applies to book/OCR typos (§9 S7).

## 11. Allowed licences and Emirati flexibility `[S1; OWN 3 Nov 2026 — allowed]`
Nabati is a flexible, "heard" tradition `[S1:2863; Caton review]`. The owner allowed the following book licences (and السجع) on 3 Nov 2026 (later); they are applied to the Khalīlī string as alternative readings and **never change the reading**. A line that fits through one is سليم and records which licence, where, and its source in `licences_used`. They are not part of v3; the questions to Bu Nasser stay open (§13).
| Licence | Scope | Source |
|---|---|---|
| Of two sūkūns, the second is voiced in recitation (counted as moving) | line | `[S1:2586; Guide 4.1(6)]` |
| Tanwīn added for the meter on a word-final consonant | line | `[S1:2579; Guide 4.1(3)]` |
| Khazm: a voweled linking letter (و/ف) at the hemistich start, outside the meter | line | `[S1:2594]` |
| The ḍarb (last foot) may change between lines | poem | `[S1:2694]` |
| السجع as a meter (`/0//0/0 /0//0/0 /00`) | poem | `[S1:2722]` |
Also in the book study (notes only, no rule): unequal hemistichs and mid-bayt small units in the مثلوث `[S1:2685, S1:2863]`; the timed pause that counts as a beat `[S1]`; poems with no fixed pattern where the reader must vowel a letter `[S1:~1570]`. Any licence must not make everything fit: it is tested on other poems internally and that test is not shown to the owner `[OWN 3 Nov]`.
- Pattern B is not a concept any more; the ṣadr and ʿajuz classes of §9 replace it, and no class carries a cost `[OWN 3 Nov]`.

### 11.1 The two-sākin fold comes before the reference `[OWN 4 Nov 2026]`
The owner's readings are phonetic, so a word may end in two sākins (`/00`). The metre hears the second one as moving (licence
two_sukun). The engine folds this inside a word (never at the line end) **before** the class reference is chosen; otherwise one
foot splits into several strings and no string wins the vote. Fields: `khalili` (raw), `khalili_metrical` (folded),
`fold_indices`. A line that fits only through the fold is سليم with `licences_used: two_sukun`; **strict** = no fold needed.
Two sākins meeting *across* words stay an R2 flag for the owner (the helping vowel, if pronounced, is written: «ما يُنطق يُكتب»).
Among library forms that share one string, the form built of basic taf'īlāt is preferred. Trials: `docs/experiments/EXPERIMENT_LOG.md`.

### 11.2 Zihāf layer `[zihāf rules, video source, received 4 Nov 2026; Asma: apply]`
Source file: `docs/knowledge/قواعد الزحافات في الشعر النبطي (Claude Code Rules).md` (cite as "the zihāf rules"; do not name the
lecturer). Config `src/emirati_poetry/config/zihaf_v1.json`; code `wazn/zihaf.py`. Principle: a zihāf drops the sākin of a sabab
khafīf only; never the watad, never the first letter of a sabab, never anything that makes `///` (R1).
The line is compared with the class reference **foot by foot** (the matched form's taf'īlāt, else the primary-first division);
each foot may stand as itself or as a listed variant:

| foot | variant | name | where |
|---|---|---|---|
| مستفعلن `/0/0//0` | مفاعلن `//0//0` | خبن | anywhere; the commonest Nabati zihāf |
| مفاعيلن `//0/0/0` | مفاعلن `//0//0` | قبض | free in the ḥashw; at the shaṭr end it acts like an ʿilla (must repeat) |
| فاعلاتن `/0//0/0` | فاعلات `/0//0/` | كف | rare licence, ḥashw |
| فعْلن / فاعل `/0/0` | فلن `//0`, فعل `/0/` | خبن, طي | الخبب / المحاورة only |

Rejected (all make `///` or a final moving letter): مستعلن, فعلاتن, فعِلن, مفاعيلُ, فعولُ.
Verdict: a line that equals the reference with listed zihāfāt is **سليم** with `zihaf_used` (`fit_with_zihaf`; not strict, not a
licence). A zihāf in the **last foot** is never accepted silently: `review: zihaf_at_end` (an ʿilla must be consistent across the
class; if it were, it would be the reference). Three numbers are now reported: strict, with licences, with licences + zihāf.
A shift of the watad inside a foot (مستفعلن heard as فاعلاتن or the reverse) is **not** a zihāf under these rules: it stays a kasr
candidate (146 of the 170 lines of 4 Nov are of this kind).

### 11.3 Poem-level balancing `[Asma, 4 Nov 2026]`
`pipeline/balance_poems.py` (`make balance`, `--apply` to write). Reference per class as in §11.1 (anchors, else the vote over all the
class's lines); a class whose reference is not a listed template gets an *elected* template (the library form most lines reach with
≤ 1 move; reported in «قوالب مقترحة», never written to the anchors). For each non-fitting line: best-first search, ≤ 3 moves, cost ≤ 4,
over the owner's own move set (harakāt 1; learned junction patterns 1; madd heard short / فِ→فِيْ 2; final consonant doubled 2);
smallest cost wins, strict before licence before zihāf; R1/R2/F1 reject a candidate; the poem is re-scanned with its corrections and any
correction that breaks a fitting line is dropped; a whole-corpus no-regression check precedes writing. Written lines carry
`marks_source = owner-balance-<date>`; every change is listed in `DS03_balance_<date>.xlsx` for the owner. No letter is ever invented.

### 11.4 Poem balance `[Asma, 4 Nov 2026]`
A poem is never cancelled for a few broken lines; it carries the size of its error. `poem.balance` (engine, `poem_analysis.jsonl`,
`poem_labels.csv`, `poems_master.jsonl`): `lines`, `lines_salim`, `pct_lines`; `bayts`, `bayts_clean` (a bayt is clean when every line of it
is سليم), `pct_bayts`, `broken_bayts` (bayt numbers); `band` = balanced (100 %), minor (≥ 90 % of lines), partial (≥ 70 %), weak (< 70 %).
The percentage is over the engine's verdict (strict, licence or zihāf all count as سليم; flagged lines count as not سليم). The datasheet
reports the band distribution and the corpus-level clean-bayt share; a poem's band is a label of the data, not a judgement of the poet.

## 12. DS03 data design
- **Numbering.** Tables follow `Emirati_Poetry_Datasets_Spec3.xlsx` (`docs/inputs/`): DS01 `data/ds01/`, DS03 `data/ds03/` (readings, scans, verdicts, letters, hemistich_labels, poem_labels.csv, injected_errors), DS12 `data/ds12/segmentation.jsonl` `[ADR-0005]`.
- **Editing surface.** `data/ds03/owner/prosodic_emirati_pronunciation.xlsx`; `ds03_sync.py {pull,scan,push,export}` is the only bridge; derived tables can be deleted and rebuilt. Several readings per hemistich are allowed; precedence expert confirmed > owner confirmed > expert draft > owner draft > llm_draft > model `[ADR-0005, 3 Nov]`.
- **Mashṭūr** poems (ZAY-0062, 0063, 0091, 0092; the Taghrūdah) have one shaṭr per bayt, position `mashtour`, id `{poem}_{n}_M` `[ADR-0005]`.
- **Exchange poems.** Links (riwāya, mujārāh, mushakah, maradda) stay in `DS01_dialogue_links.csv`; linked poems share one `group_id` and one split and are never plagiarism positives `[ADR-0002]`. Mujārāh keeps the rhythm and rhyme of an earlier poem: a chain, each following the one printed before it `[OWN 29 Oct]`. Mujārāh and qalṭah poems in a group should share baḥr and qāfiya (consistency evidence and an evaluation slice) `[BN-N pp.6–7]`. المشاكاة opens with Sheikh Zayed, the answer printed after it; المردّة is the reverse `[OWN 29 Oct]`.
- **Splits and gold.** Splits are DS01's (poem-level), DS01 is 503 poems; gold targets and the poet-disjoint slice (7 test poems, 6 unseen poets) reported separately `[ADR-0006, OWN 31 Oct]`. All 1,328 DS03 readings are owner-confirmed `[OWN 3 Nov]`.
- **Training export** takes confirmed readings only; input is the raw line and neighbours, target the reading; no blueprint, meter or lock in the input `[ADR-0005]`.
- **DS03-v3 outputs** `[v3 §12]`. Per shaṭr: `reading_id`, `reading.source`, `reading.status`, `class` (sadr/ajuz/line/part_n), `khalili` + `khalili_map[]`, `rule_flags[]`, `units[]` (§6 names, + `extra_sakin`), `tafilat[]`, `match {form_id, bahr, tarooq}`, `verdict {wazn, qafiya, status ok/review, label_origin}`, `licences_used[]`, `kasr_spans_L0[]`. Per poem: `bahr`, `tarooq_sadr`, `tarooq_ajuz`, `meter_category`, `bayt_form` (replaces `is_mashtour`, kept as derived), `rhyme_structure`, `reference_sadr`/`reference_ajuz` (or line/part_n), fit counts per class. **No `pattern` and no `numeric_2_3`.**
- **Validator** (`ds03_schema_and_rules`): `khalili` recomputes from the letters; `units` tile it exactly using only §6 names; no سليم line has an R1/R2 flag; no مفاعي/مستف label; no فاصلة unit; no `numeric_2_3` or `pattern` field.
- **Annotation fields from the book study** (optional extras for DS03/DS04): `n_hemistichs` 2/3/4; sadr/ajuz rawī and state; radf; pre-rawī vowel; `rhyme_extension`; `rhyme_equivalence`; `bahr_nabati` and `bahr_classical_analogue`; `khazm_present`, `sakt_ha`, `two_sukun`; `genre` (mushaka, mujara, reply, tagh-rudah, humour-reproach, riddle); `purpose`; `opening_type`; `section`; `style_period` (classical-shaped vs 20th-century Emirati); `register`. المجاراة, المعاياة, الزهيري, الحداء have no definition in the books: do not derive rules for them `[S1 gaps]`.
- **Evaluation** `[ADR-0006; project plan]`: poem-level splits; bootstrap intervals over poems; report that test gold was produced by correcting drafts and also the 108 lines that started from Bu Nasser's marks.

## 13. Questions for Bu Nasser (v3 §13), as answered by the owner on 3 Nov 2026 (night)
1. **Same-rhythm forms:** none is dropped; the label follows the tashkeel (§7). *Answered.*
2. **ع of مستفْع** is sākin (`/0/00`); `//00` is "وتد مجموع + ساكن". *Answered.*
3. **التغرودة / الحدا / الونّة** and the meaning of «مثناية»: deferred to another phase. Until then both names are reported (`TODO(expert)`).
4. **Shaṭr-end sub-forms:** only the forms listed per baḥr (1b, 5b, 7a–c, 8b); a mix of forms of one baḥr in a class is `review: tarooq_mix`, not كسر. *Accepted.*
5. **الشيباني:** three مفاعيلن. *Accepted.*
6. **Final moving letter with no written ishbāʿ:** flag F1; the engine never adds ishbāʿ. *Accepted.*
7. **مثلوث / مربوع:** each part is compared with the same part of the other abyat; report, do not judge the rhyme. *Accepted.*
8. **Rhyme letters:** the standard definitions are used. *Accepted.*
9. **The five book allowances** (§11): allowed. *Accepted.*
10. **Sixth basic taf'īlah** (مفعولاتْ vs فاعل): label only, no effect on scanning. *Accepted.*
11. **The 32 custom blueprints that were exactly a named meter one final element short** (17 السريع, 15 اللعبوني): accepted as forms of that meter; the rescan re-derives them in Khalīlī and lists the ones it cannot match. *Accepted.*
Still `TODO(expert)`: Q3 only. Answers are logged in `docs/expert-rulings.md`.

## 14. Where everything else is
- References (read-only): `EXPERT_RULES_v3.md`, `BN_NOTES_2026-11_nabati_wazn.md`, the notes PDF (open once for Step 3b; path in `RIGHTS.md`).
- The log: `docs/expert-rulings.md`. Decisions: `docs/decisions/` (ADR-0007 for the method change). Reading marks: `docs/conventions/reading-marking.md`.
- Skills: `.agents/skills/dialect-normalisation-and-pronunciation/` (L0→L3) and `.agents/skills/nabati-wazn-rhyme-engine/` (Khalīlī string → verdicts). Both point here.
- Archive (history only, each with a pointer header): `docs/archive/Emirati_Nabati_Prosody_Complete_Guide.md`, `docs/archive/NABATI_METERS_GUIDELINE.md`, `docs/archive/Nabati_Rules_from_Books.md`.
