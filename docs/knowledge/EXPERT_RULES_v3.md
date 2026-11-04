# Expert Rules v3.2: Emirati Nabati Prosody
# قواعد الوزن في الشعر النبطي الإماراتي (الإصدار ٣٫٢)

**Version 3.2, 3 Nov 2026 (night).** Binding (expert rulings of 3 Nov 2026).

This version replaces Expert Rules v2 (29 Oct 2026, the 2s/3s method). It also overrides any part of `docs/knowledge/NABATI_METERS_GUIDELINE.md` that conflicts with it.

**Changes in 3.2 (owner's answers to §13, 3 Nov 2026 night):**
- **Q1:** no taf'īlah is dropped. Same-rhythm forms stay as separate forms and the label follows the **tashkeel**: فاعلا is pronounced fāʿilā (ends in a madd alif), فاعلن fāʿilun (ends in nūn sākin); likewise مستفعْ and فعْلان. §7.4 is rewritten.
- **Q2:** the ع of مستفْع is sākin (`/0/00`). `//00` is named "وتد مجموع + ساكن".
- **Q3:** deferred to another phase; shared templates are reported with both names.
- **Q4–Q11:** accepted as the defaults written in §13 (Q9 on the five book allowances: allowed). §13 is marked answered.

**Changes in 3.1 (same day as 3.0):**
- **One consistency rule replaces Pattern A/B.** Every ṣadr is checked against the poem's other ṣadrs, and every ʿajuz against its other ʿajuz (Bu Nasser, 3 Nov 2026).
- **The 2s and 3s are dropped completely,** together with the divider rules and group exclusivity, because Bu Nasser does not prefer them. Units now follow the notes' list of asbāb and awtād exactly (§6).
- **R2 wording confirmed** by the owner.
- **The notes are registered as a source** (owner, 3 Nov 2026), and their example verses become test fixtures once the owner has checked them.

**Scope:** Emirati Nabati poetry only. Fuṣḥā prosody is out of scope. The Fuṣḥā sections of the notes (pp. 8–9, and the Fuṣḥā equivalents on p. 10) were left out on purpose.

**Sources**
- **[BN-N p.X]**: Bu Nasser's course notes «قضايا الوزن في الشعر النبطي» (15 pp., received 3 Nov 2026), source id `BN-NOTES-2026-11`. The page number follows.
- **[BN-R]**: Bu Nasser's rulings at the 3 Nov 2026 meeting, as the owner recorded them.
- **[OWN]**: the owner's dialect rules and rulings (30–31 Oct, 2–3 Nov 2026). These still apply unless this file says otherwise.

**Citation:** the rule set is still called "Expert Rules". Never name the video lecturer behind v2. Bu Nasser, the project's one expert, may be named.

**No verse in this file.** Example verses in the notes are cited by page only, as «[بيت: BN-N p.X <baḥr>]». Strings of `/` and `0` are not verse and may be used freely.

---

## 0. What changed from v2 (read this first)

| Area | v2 (29–30 Oct) | v3.1 (3 Nov) | Source |
|---|---|---|---|
| Scanning representation | 2s and 3s, split with divider rules | Khalīlī `/` `0` string → asbāb and awtād (the notes' list) → matched against the baḥr's taf'īlāt | BN-N pp.11–12, BN-R |
| 2s and 3s, divider rules, group exclusivity | the segmentation algorithm | **dropped**: Bu Nasser does not prefer them. No 2/3 field, view or check remains | BN-R, OWN |
| Consistency | Pattern A (all hemistichs alike) or Pattern B (ṣadrs alike, ʿajuz alike) | **one rule:** every ṣadr agrees with the poem's ṣadrs, every ʿajuz with its ʿajuz. No pattern attribute | BN-R |
| Moving letters in a row | never 4 | **never 3**: at most 2 mutaḥarrik in a row | BN-R |
| Two sākins in a row | final heavy cluster marked "+C" | **two sākins meet only at the end of a word or the end of a shaṭr** | BN-R, confirmed OWN |
| Taf'īlāt | 6 (مستفعلن، فاعلاتن، فاعلن، فعلن/فاعل، مفاعيلن، فعولن) | 6 basic + 17 derived forms, **minus مفاعي and مستف** | BN-N p.11, BN-R |
| الشيباني | مفاعيلن ×4 | **مفاعيلن ×3** per shaṭr | BN-N p.14 |
| المنكوس | its own template | **= الهلالي التام + two rhymes** (ṣadr rhyme and ʿajuz rhyme throughout) | BN-N p.13 |
| Bayt forms | ṣadr + ʿajuz, or mashṭūr | also **مثلوث** (3 parts) and **مربوع** (4 parts); الونّة is often مثلوث | BN-N p.5, p.13 |
| Qāfiya | rawī + tail | + a poem-level **rhyme structure**: مهملة / مضمومة / تغرودة | BN-N p.6, p.14 |

---

## 1. Precedence

1. Dated expert rulings in `docs/expert-rulings.md`, newest first. This includes [BN-R] of 3 Nov 2026.
2. This file (Expert Rules v3.1, from [BN-N] and [BN-R]).
3. The owner's dialect rules and rulings [OWN].
4. `NABATI_METERS_GUIDELINE.md`, where it does not conflict with the above.
5. Older summaries, videos and workbooks.

**Rule zero always applies to pipelines.** No agent, script or model changes an owner-written or owner-confirmed field, above all pronunciation and tashkeel.

---

## 2. Nabati terms [BN-N pp.5–7]

| Term | Meaning | Engine use |
|---|---|---|
| البيت المثنائي | ṣadr + ʿajuz (two facing hemistichs) | `bayt_form = muthanna` |
| البيت المثلوث / المربوع | 3 / 4 hemistichs per bayt | `bayt_form = mathlouth / marbou` |
| المشطور (تغرودة) | each hemistich counts as a bayt | `bayt_form = mashtour` |
| الصدر | first hemistich; also called المبدأ / المنشا / المشد | consistency class `sadr` |
| العجز | second hemistich; also called التطبيق / القفل | consistency class `ajuz` |
| الناعشة | rhyme (last word) of the ṣadr | ṣadr rhyme |
| القارعة (= الجارعة) | rhyme (last word) of the ʿajuz | ʿajuz rhyme |
| العروض / الضرب / الحشو | last taf'īlah of the ṣadr / of the ʿajuz / all other taf'īlāt | variants are expected mainly at the start and end of a shaṭr (§8) |
| القصيدة / القطعة | ≥ 7 abyat with one wazn and qāfiya / fewer than 7 | poem metadata |
| البحر (وزن القصيدة) | the rhythm repeated in every bayt of the poem: a sequence of taf'īlāt | — |
| التفعيلة | a sound unit of moving and still letters | — |
| الطَّرْق | the baḥr or melody a poem uses (e.g. «على طرق الهلالي») | — |
| الطاروق (ج. الطواريق) | mainly used by Qalṭah poets: the melody or the baḥr. A ṭārūq comes from changing a baḥr's melody by adding, repeating or dropping a taf'īlah (or part of one) | `tarooq` = a named variant (form) of a baḥr |
| الكسر | a flaw in the poem's wazn: the poet did not keep the line on the poem's own melody and taf'īlāt | kasr is judged against the poem's own lines (§11) |

**Resolved TODO(expert) items:**
- al-Ṭarooq / al-Ṭawāreeq: see the table above.
- shadd / qafl / qāriʿa in the Al-Majidi book: qafl = ʿajuz; qāriʿa = ʿajuz rhyme; mashadd (المشد) = ṣadr, which is probably the book's "shadd". Check that the book uses them in the same sense.

---

## 3. Phonetic writing (الكتابة العروضية) [BN-N p.12]

Two rules: **what is pronounced is written; what is not pronounced is not written** (ما يُنطق يُكتب، وما لا يُنطق لا يُكتب).

| Pronounced, so written (added letters) | Not pronounced, so not written (dropped letters) |
|---|---|
| هذا → هاذا | واسمع → وسمع |
| يدّها → يدْدَها (shaddah split) | طلع القمر → طلعلقمر |
| داود → داوود | جمال الشّمس → جمالشْشَمس |
| الذي → اللذي | أنا وانته → أنا ونته |
| به → بهي (ishbāʿ) | |
| قلبٍ → قلبن (tanwīn written as nūn) | |

**Owner conventions that stay unchanged [OWN]:**
- **Unmarked letters depend on who wrote the reading.**
  - In an owner reading, an unmarked letter is not pronounced and is dropped. The exception is a madd letter after its short vowel.
  - In a full Bu Nasser reading, an unmarked consonant is pronounced, and counts as sākin by his definition (§4).
  - Branch on `reading.source`, never on a global flag.
- **Scan only what is written.** Never add a sukūn, vowel, ishbāʿ or tanwīn to make a line fit.
- **Poetic reading differs from everyday speech** (ruling of 2 Nov). The reading is the poetic one.
- **The dialect rules are unchanged:**
  - cluster holding vs epenthesis
  - guttural resyllabification
  - unwritten tanwīn al-kasr
  - variable-length particles
  - waṣl and madd shortening across words
  - the poem-wide anchor algorithm
- **The notes' example verses are book text, not readings.** They are written in book spelling with only a few marks.
  - Store them as L0, with Bu Nasser's marks kept verbatim.
  - The owner writes the L3 reading (phonetic writing) for each one, keeping every mark he wrote.

---

## 4. Letter states → the Khalīlī string [BN-N p.11]

**Definitions [BN-N p.11]:**
- **mutaḥarrik:** a letter carrying fatḥa, kasra or ḍamma.
- **sākin:** a letter carrying no vowel, or one of the weak letters و ا ي acting as madd.

The notes give two ways to write a scan. This project uses the first: `/` (written ا in the notes) under every moving letter and `0` under every still one.

| In the reading | State | Symbol(s) |
|---|---|---|
| letter + fatḥa / kasra / ḍamma | mutaḥarrik | `/` |
| letter + sukūn | sākin | `0` |
| ا / و / ي as madd after its short vowel | madd | `0` |
| shaddah | sākin + mutaḥarrik | `0/` |
| tanwīn (or the nūn written for it, as in قلبن) | mutaḥarrik + nūn sākin | `/0` |
| hamzat al-waṣl, sun-letter lām, other silent letters | silent | (none) |
| unmarked letter in an **owner** reading, not madd | silent | (none) |
| unmarked consonant in a full **Bu Nasser** reading | sākin | `0` |
| letter added by phonetic writing (ishbāʿ ي, داوود …) | as marked | `/` or `0` |

**Worked words from the notes:**
- يا حبيبي → `/0 //0 /0` [BN-N p.11]
- فاتْ → `/00` (السبب المذال / المتوالي) [BN-N p.11]

**Second way in the notes (syllables), for display only:** `/0` = long (—), a lone `/` = short (ب), `/00` = — o. So يا حبيبي = — ب — —.

Every symbol keeps a pointer to its word index, its L3 character offset and its L0 (`raw_book_text`) character offset. That pointer is how a kasr comes back as a character span in L0.

---

## 5. Hard rules (3 Nov 2026) [BN-R]

### R1. At most two moving letters in a row
> «لا يلتقي في الشعر النبطي أكثر من حرفين متحركين»

- **Check:** the substring `///` never occurs in a shaṭr's Khalīlī string. Count across word boundaries within the shaṭr.
- **Consequences:**
  - الفاصلة الصغرى (`///0`) and الفاصلة الكبرى (`////0`) do not occur in Nabati.
  - السبب الثقيل (`//`) occurs only as the start of a وتد مجموع (`//0`).

### R2. Two sākins meet only at the end of a word or the end of a shaṭr
> Confirmed by the owner on 3 Nov 2026. The wording first relayed had a slip in its first clause.

- **Check:** every `00` (madd included) at symbols *i*, *i+1* must pass one of two tests:
  - both symbols belong to the **same word** and *i+1* is that word's last pronounced letter; or
  - *i+1* is the shaṭr's last symbol.
- **Fails:** `00` at the start or in the middle of a word.
- **Across words:** two sākins never meet across a word boundary, because the second one would be at the start of the next word. There, the owner's madd-shortening rule applies (يا الشوق → يَشْشَوق).

### F1. A shaṭr ending on a moving letter (check flag)
- **When:** the last pronounced symbol is `/` (a short vowel with no madd or sukūn written).
- **Action:** raise flag F1. Ishbāʿ is written in phonetic writing (به → بهي, BN-N p.12), so the engine never adds it. TODO(expert) §13 Q6.

### What a violation means
- **Never change the reading.** Record `rule_flags[] = {rule, symbol_span, L0_span}`.
- **The shaṭr gets `status = review`.** The owner checks her reading: a missing sukūn, a cluster or waṣl choice, or a book typo. The line cannot be سليم while a flag is open.
- **No Nabati taf'īlah contains `///`, or a `00` that is not at its end** (see §7). So a line with an R1/R2 violation can never match a baḥr template. Once the owner confirms the reading, the template check reports **كسر في الوزن** on its own; no extra rule is needed.

---

## 6. Units: the asbāb and awtād, exactly as in the notes [BN-N p.11]

The notes list six units from Fuṣḥā prosody and say most of them also hold in Nabati. They add السبب المذال as a seventh. These seven are the only unit names the engine uses.

| Unit | Symbols | Abbrev. | Engine name | In Nabati (with R1/R2) |
|---|---|---|---|---|
| سبب خفيف | `/0` | س.خ | `sabab_khafif` | yes |
| سبب ثقيل | `//` | — | `sabab_thaqil` | not on its own: two moving letters must be followed by a sākin (R1), so it only appears as the start of a وتد مجموع |
| وتد مجموع | `//0` | و.م | `watad_majmu` | yes |
| وتد مفروق | `/0/` | — | `watad_mafruq` | not needed by any taf'īlah in §7; kept for validation only |
| فاصلة صغرى | `///0` | — | `fasila_sughra` | **no** (R1) |
| فاصلة كبرى | `////0` | — | `fasila_kubra` | **no** (R1) |
| السبب المذال (المتوالي) | `/00` (e.g. فاتْ) | س.م | `sabab_mudhal` | yes, only at the end of a word or the end of a shaṭr (R2) |

**One gap.** The derived forms مستفعلان، فاعلان، فعولْ end in `//00`, which is none of the seven units. The engine shows it as وتد مجموع followed by an extra sākin (`watad_majmu` + `extra_sakin`, written "و.م+ساكن") and does not invent a name for it. TODO(expert) §13 Q2.

**Why the old 2s and 3s were not the asbāb.**
- A "2" has the same shape as a سبب خفيف, and a "3" the same shape as a وتد مجموع.
- But the 2/3 method had only those two pieces and cut after every sākin. So it could not show سبب ثقيل, وتد مفروق or السبب المذال, and it needed divider rules of its own.
- v3.1 uses the asbāb and awtād directly. The 2/3 numbers are gone.

---

## 7. Taf'īlāt [BN-N p.11] + [BN-R]

### 7.1 The six basic taf'īlāt (underlined in the notes)

| Taf'īlah | Khalīlī | Asbāb and awtād |
|---|---|---|
| مُسْتَفْعِلُنْ | `/0/0//0` | س.خ + س.خ + و.م |
| فَاعِلَاتُنْ | `/0//0/0` | س.خ + و.م + س.خ |
| فَاعِلُنْ | `/0//0` | س.خ + و.م |
| فَعُولُنْ | `//0/0` | و.م + س.خ |
| مَفَاعِيلُنْ | `//0/0/0` | و.م + س.خ + س.خ |
| مَفْعُولَاتْ | `/0/0/00` | س.خ + س.خ + س.م |

### 7.2 Derived forms (not underlined: variants of the six through use, or through adding or dropping parts)

| Form | Khalīlī | Asbāb and awtād | Note |
|---|---|---|---|
| مستفعلْ | `/0/0/0` | س.خ + س.خ + س.خ | same rhythm as v2's مفعولن |
| مُتَفْعِلُن | `//0//0` | و.م + و.م | written **مفاعِلن** in the Hilālī (p.13); same rhythm as v2's مفاعلن |
| مستفعْ | `/0/00` | س.خ + س.م | notes mark sukūn on ف only; ع read sākin by analogy with فاعْ. **TODO(expert) §13 Q2** |
| فاعلْ | `/0/0` | س.خ + س.خ | covers مستف |
| فِعِلْ | `//0` | و.م | |
| مستفعلان | `/0/0//00` | س.خ + س.خ + و.م+ساكن | |
| فاعلا | `/0//0` | س.خ + و.م | same rhythm as فاعلن; separate form, told apart by the madd alif (v3.2 §7.4) |
| مفاعيلان | `//0/0/00` | و.م + س.خ + س.م | |
| فاعلان | `/0//00` | س.خ + و.م+ساكن | |
| فاعِلاتان | `/0//0/00` | س.خ + و.م + س.م | |
| فعولْ | `//00` | و.م+ساكن | |
| فعولات | `//0/00` | و.م + س.م | |
| فعْلان | `/0/00` | س.خ + س.م | same rhythm as مستفعْ; separate form (alif + nūn), v3.2 §7.4 |
| فاعْ | `/00` | س.م | |
| فا | `/0` | س.خ | |

### 7.3 Removed by the expert [BN-R 3 Nov 2026]

| Removed | Rhythm | Use instead | Reason |
|---|---|---|---|
| **مفاعي** | `//0/0` | **فعولن** | Same rhythm. It was introduced only to make the written taf'īlāt of a shaṭr look tidier. |
| **مستف** | `/0/0` | **فاعل** | Same rhythm, same reason. |

The engine never emits these two labels, and the validator rejects them.

### 7.4 Label policy (3.2)

- A taf'īlah's identity is its Khalīlī string plus, where two forms share a rhythm, **how the last syllable is pronounced** in the reading.
- **Same-rhythm pairs stay separate** (owner, 3 Nov 2026; nothing is dropped):
  - فاعلن (`/0//0`, ends in nūn sākin) ≠ فاعلا (`/0//0`, ends in a madd alif: fāʿilā)
  - مستفعْ (`/0/00`) ≠ فعْلان (`/0/00`, ends in alif + nūn)
  - The engine picks the label from the last letters of the shaṭr's reading (madd ا → the ـا form; ن with sukūn → the ـن form). If the reading does not decide it, the label comes from the matched template, then the basic form.
- **The label comes from the matched baḥr template** otherwise (`//0//0` is مفاعِلن in الهلالي, مُتَفْعِلن elsewhere). With no template (a custom pattern) use the basic form of that rhythm, else the first form listed in the notes.
- Identity for matching is always the Khalīlī string; a label never changes a verdict.

---

## 8. Buḥūr

### 8.1 Categories [BN-N p.10]
- **صافية (pure):** built on one repeated taf'īlah. These are the Nabati الهزج، الرجز، الرمل، المتقارب، المتدارك (= لحن الرجد).
  - For a pure baḥr, the number of taf'īlāt per shaṭr comes from the poem itself.
- **مختلطة (mixed):** الهلالي، الصخري، المسحوب، الهجيني، المديد (النبطي)، الممتد (النبطي).
- **The list is open.** One published reference counts 11 buḥūr with 119 ṭawāreeq; another puts it above 150, known and innovated together. A consistent custom pattern stays valid.
- **Data field:** `meter_category ∈ {safi, mukhtalit}`, computed automatically from the template.

### 8.2 Named buḥūr in the expert's notes (taf'īlāt per shaṭr) [BN-N pp.13–14]

| # | Baḥr / ṭārūq | Taf'īlāt | Khalīlī | Form and rhyme notes | Example |
|---|---|---|---|---|---|
| 1a | الهلالي (تام) | فعولن مفاعيلن فعولن مفاعيلن | `//0/0//0/0/0//0/0//0/0/0` | zihāf and ʿilal (dropping and adding at the start and end of shaṭrs) give varied shapes | «[بيت: BN-N p.13 الهلالي]» |
| 1b | الهلالي (الشائع) | فعولن مفاعيلن فعولن مفاعِلن | `//0/0//0/0/0//0/0//0//0` | the most common shape | same |
| 2 | المنكوس | = الهلالي التام | same as 1a | **مضمومة:** two rhymes, one for the ṣadrs and one for the ʿajuz, across all abyat | «[بيت: BN-N p.13 المنكوس]» |
| 3 | المسحوب | مستفعلن مستفعلن فاعلاتن | `/0/0//0/0/0//0/0//0/0` | | «[بيت: BN-N p.13 المسحوب]» |
| 4 | الصخري | مفاعيلن مفاعيلن فعولن | `//0/0/0//0/0/0//0/0` | | «[بيت: BN-N p.13 الصخري]» |
| 5a | الهجيني الطويل (تام) | مستفعلن فاعلن مستفعلن فاعلن | `/0/0//0/0//0/0/0//0/0//0` | Hajīnī ṭawāreeq: الطويل، المجزوء، القصير، المجرور. Only الطويل has a template in the notes | «[بيت: BN-N p.13 الهجيني]» |
| 5b | الهجيني الطويل (الشائع) | مستفعلن فاعلن مستفعلن فاعل | `/0/0//0/0//0/0/0//0/0/0` | the most common: the last فاعلن is cut to فاعل | same |
| 6 | الونّة (طاروق الهوبال) | مستفعلن مستفعل | `/0/0//0/0/0/0` | varied shapes; the bayt is often **مثلوث** | «[بيت: BN-N p.13 الونّة]» |
| 7a | الردح الممدود | مستفعلن مستفعلن فا | `/0/0//0/0/0//0/0` | | «[بيت: BN-N p.14 الردح]» |
| 7b | الردح الممدود | مستفعلن مستفعلن فاع | `/0/0//0/0/0//0/00` | | same |
| 7c | الردح الواقف | فاعلاتن فاعلاتن فا | `/0//0/0/0//0/0/0` | | «[بيت: BN-N p.14 الردح الواقف]» |
| 8a | التغرودة (تامة) | مستفعلن مستفعلن | `/0/0//0/0/0//0` | **mashṭūr:** every shaṭr end (nāʿisha and qāriʿa) is on **one rawī**, and each shaṭr is called a bayt. Old taghārīd mostly have ≤ 7 abyat. The notes add «ومن شروطها أن تكون مثناية» (TODO(expert): does this mean the shaṭrs come in pairs, two per row? §13 Q3). Modern forms drift from this, but the baḥr is the same | «[بيت: BN-N p.14 التغرودة]» |
| 8b | التغرودة (الشائعة) | مستفعلن مستفعل | `/0/0//0/0/0/0` | the most common ṭārūq (a short syllable dropped from the last taf'īlah) | same |
| 9 | الحدا | مستفعلن مستفعلن | `/0/0//0/0/0//0` | its ṭawāreeq are used in الحداء، السامري، القلطة | «[بيت: BN-N p.14 الحدا]» |
| 10 | اللعبوني | فاعلاتن فاعلاتن فاعلن | `/0//0/0/0//0/0/0//0` | | «[بيت: BN-N p.14 اللعبوني]» |
| 11 | الشيباني / اللويحاني | مفاعيلن مفاعيلن مفاعيلن | `//0/0/0//0/0/0//0/0/0` | | «[بيت: BN-N p.14 الشيباني]» |

All 16 forms pass R1 and R2 (checked by script).

### 8.3 Shared templates: the Khalīlī string alone cannot tell these apart

| Same string | Decide by | Default when unclear |
|---|---|---|
| الهلالي التام = المنكوس | **rhyme structure:** مضمومة → المنكوس; مهملة → الهلالي | report both |
| التغرودة التامة = الحدا | **bayt form + rhyme:** mashṭūr with one rawī on every shaṭr → التغرودة | report both; TODO(expert) §13 Q3 |
| التغرودة الشائعة = الونّة | **bayt form:** مثلوث → الونّة; mashṭūr with one rawī → التغرودة | report both |

Also: الردح (فا) is a **prefix** of المسحوب, so a Masḥūb shaṭr missing its last sabab looks like Radḥ. Poem-level consistency decides.

### 8.4 Conflicts with older docs (the newer source wins)
- **الشيباني:** ×3, not ×4.
- **المنكوس:** defined by its rhyme structure, not by a template of its own.
- **اللعبوني:** now has a template (row 10).
- **Buḥūr in the guideline that the notes don't cover keep their guideline templates.** These are المديد، الرمل، الخبب، الهجيني القصير، الممتد، الردة، المشوبي، العرضة، العازي and any others. Each must still be re-checked:
  - against R1/R2;
  - so that no مفاعي or مستف label remains;
  - and الخبب must use فعْلن (`/0/0`), never فَعِلن (`///0`), which R1 forbids.

---

## 9. Qāfiya [BN-N pp.5–6]

### 9.1 Rhyme letters
The notes name six rhyme letters, of which الروي is the most important: **الروي، الوصل، الخروج، الردف، التأسيس، الدخيل**.

- **Phase 1:** check the rawī and the rhyme tail, as now.
- **Capstone:** the other five letters.
- **TODO(expert) §13 Q8:** do the standard definitions of these letters hold in Nabati?

### 9.2 Poem rhyme structure (new poem-level attribute `rhyme_structure`)

| Value | Meaning | What to check |
|---|---|---|
| `muhmala` (القصيدة المهملة) | only the qāriʿa (ʿajuz rhyme) is binding; ṣadr endings are free | ʿajuz only |
| `madmouma` (المضمومة / الملمومة) | one rhyme for all ṣadrs (nāʿisha) and one for all ʿajuz (qāriʿa) | both |
| `taghrouda` | every shaṭr end on one rawī | every shaṭr |
| mathlūth / marbūʿ | **TODO(expert) §13 Q7** | report, do not judge |

**Rule:** a ṣadr-ending mismatch in a `muhmala` poem is **not** a كسر في القافية.

### 9.3 Rhyme flaws are evidence for a human, never an automatic verdict
- **دوس القافية (الإيطاء):** the same rhyme word with the same meaning in two or more abyat. Most allow it after the 7th bayt, or when the meaning differs (جناس).
  - The engine flags `possible_dous` when the same rhyme-word string recurs within 7 abyat.
  - A human judges the meaning.
- **عسف القافية:** forcing a word to fit the rhyme by bending its usual meaning or letters. Not machine-detectable in Phase 1; capstone critique only.

---

## 10. Exchange poems [BN-N pp.6–7]

- **المجاراة:** same meaning, wazn and qāfiya. It needs no relationship between the two poets.
- **القلطة (المحاورة الارتجالية):** both poets keep the same wazn and qāfiya.
- **المشاكاة / المردّة (الردّ):** a complaint and its reply. The notes state no wazn or qāfiya constraint.
- **Engine use:**
  - Within an exchange group (`group_id`), mujārāh and qalṭah poems should share baḥr and qāfiya. That gives consistency evidence and an evaluation slice.
  - Mujārāh is not plagiarism (unchanged).

---

## 11. Scanning algorithm v3.1 (deterministic: no LLM anywhere)

**S0. Inputs**
- Shaṭr readings, ranked `expert > owner > model > llm_draft`, then `confirmed > draft > disputed`.
- L0 text with its offset map.
- Poem-level data: bayt order, `bayt_form`, `group_id`.

**S1. Letter states (§4)**
- Unmarked letters branch on `reading.source`.
- Shaddah and tanwīn expand as in §4.

**S2. Khalīlī string**
- Turn the letter states into a `/0` string.
- Keep a per-symbol map (word index, L3 offset, L0 offset) and the word boundaries.

**S3. Hard checks: R1, R2, F1 (§5)**
- Record violations as `rule_flags`.
- Never edit the reading.

**S4. Template library**
- The forms in §8.2, plus the guideline buḥūr after the §8.4 re-check.
- Plus a pure-baḥr generator: one basic taf'īlah repeated *n* times.
- Last-slot variants are allowed **only** where a baḥr lists them (1b, 5b, 7a–c, 8b). **TODO(expert) §13 Q4.**

**S5. Consistency classes and references (Bu Nasser, 3 Nov 2026)**
- **The classes are ṣadr and ʿajuz.** Every ṣadr is compared with the poem's other ṣadrs, and every ʿajuz with its other ʿajuz. There is no Pattern A/B.
- **Mashṭūr poems** (Taghrūdah) have one class: all shaṭrs.
- **Mathlūth / marbūʿ** bayts: one class per part position (part 1 with part 1, and so on). This is an extension of the ruling; **TODO(expert) §13 Q7.**
- **Each class's reference** is the most frequent Khalīlī string among its lines that have no open rule flag.
  - If two strings tie, prefer the one that matches a listed form, then the one carried by an expert reading.
  - If it is still tied, report both and set `status = review`.

**S6. Naming the baḥr**
1. Match each class reference against the template library.
2. **Both references match forms of the same baḥr** → that baḥr.
   - The ṣadr and ʿajuz may use different forms, e.g. the full form in the ṣadr and the common form in the ʿajuz.
   - Record the ṭārūq per class.
3. **Shared templates** → apply the §8.3 tie-breaks.
4. **The references match different buḥūr, or only one of them matches** → report what each class matched and set `status = review`.
5. **Neither reference matches** → a **custom pattern** (نمط خاص).
   - Parse it with the §7 tables and report the nearest named form by edit distance.
   - The list is open: a consistent custom pattern is valid.

**S7. Line verdict (wazn): each line against its class reference**

| Case | Outcome |
|---|---|
| equal to the class reference | **سليم** |
| equal to a *different form of the same baḥr* (e.g. 1a vs 1b) | `review: tarooq_mix`. Not a kasr until Bu Nasser rules (§13 Q4) |
| anything else | **كسر في الوزن** candidate: align the symbols to the reference (edit distance) and map the differing symbols to **L0 character spans** |
| a single-letter print/OCR fix makes the line fit | **خطأ طباعي** candidate, logged and never applied |
| unresolved readings or open rule flags | abstain (`review`) |

**S8. Display**
- Parse the line with the matched template into asbāb and awtād (§6) and taf'īlāt labels (§7.4).

**S9. Qāfiya**
- Check per `rhyme_structure` (§9.2).
- Flag `possible_dous` (§9.3).

**S10. Poem summary**
- baḥr and ṭārūq per class, `meter_category`, `bayt_form`, `rhyme_structure`
- the class references
- fit counts per class, and flags

**Worked example (symbols only)**

- **Fits:** a ṣadr with `/0/0//0 /0/0//0 /0//0/0` matches المسحوب (row 3).
  - Asbāb and awtād: س.خ س.خ و.م | س.خ س.خ و.م | س.خ و.م س.خ
  - Taf'īlāt: مستفعلن مستفعلن فاعلاتن
- **Kasr:** a ṣadr with `/0/0//0 /0/0/0 /0//0/0`, in a poem whose ṣadr reference is the Masḥūb string, is one symbol short.
  - Alignment shows one `/` missing at symbol index 12 (0-based): the وتد مجموع of the 2nd مستفعلن reads as a سبب خفيف.
  - The kasr span is the L0 characters mapped to symbols 11–13.
  - The 29 Oct list had no taf'īlah for `/0/0/0`. In v3.1 it is مستفعلْ, but the line still does not match the ṣadr reference, so it stays a kasr candidate.

---

## 12. Outputs (DS03-v3 proposal)

**Per shaṭr:**
- `reading_id`, `reading.source`, `reading.status`. The reading itself is copied read-only.
- `class` (`sadr` / `ajuz` / `line` / `part_n`)
- `khalili` (string) and `khalili_map[]`
- `rule_flags[]`: rule, symbol span, L0 span
- `units[]`: unit name from §6 (+ `extra_sakin` where needed), symbol span
- `tafilat[]`: label, khalili, symbol span, L0 span
- `match`: `form_id`, `bahr`, `tarooq`
- `verdict`: `wazn`, `qafiya`, `status` (ok / review), `label_origin` (engine / owner / injected)
- `kasr_spans_L0[]`

**Per poem:**
- `bahr`, `tarooq_sadr`, `tarooq_ajuz`, `meter_category`
- `bayt_form` (replaces `is_mashtour`; keep `is_mashtour` as derived for backward compatibility)
- `rhyme_structure`
- `reference_sadr`, `reference_ajuz` (or `reference_line` / `reference_part_n`)
- fit counts per class
- **No `pattern` field and no 2/3 field.**

**Validator (`ds03_schema_and_rules`) checks:**
- `khalili` recomputes from the letters.
- `units` tile `khalili` exactly, using only §6 names.
- No line marked سليم has an R1/R2 flag.
- No مفاعي or مستف label.
- No فاصلة unit.
- No `numeric_2_3` or `pattern` field.

---

## 13. Questions for Bu Nasser (أسئلة للخبير) — answered by the owner on 3 Nov 2026 (night); Q3 deferred

١. «فاعلن» و«فاعلا» لهن نفس الوزن (/0//0)، و«مستفعْ» و«فعْلان» نفس الوزن (/0/00). هل نحذف «فاعلا» وحدة من الثنتين مثل ما حذفنا «مفاعي» و«مستف»؟ ولو نخليهن، متى نستخدم كل وحدة؟

٢. «مستفْع» في الصفحة ١١: العين ساكنة (مُسْتَفْعْ = /0/00) ولا متحركة؟ وفي «مستفعلان» و«فاعلان» و«فعولْ» آخرها وتد مجموع وبعده ساكن (//00)، وهذا مو من الأسباب والأوتاد المذكورة في الكتيّب. شو نسميه؟

٣. «التغرودة التامة» و«الحدا» نفس التفعيلات (مستفعلن مستفعلن)، و«التغرودة الشائعة» و«الونّة» نفس التفعيلات (مستفعلن مستفعل). هل نفرق بينهم بشكل البيت والقافية (مشطور بروي واحد = تغرودة، مثلوث = ونّة)؟ وشو اللي يميز الحدا؟ وفي الكتيّب عن التغرودة «ومن شروطها أن تكون مثناية»: يعني الأشطر تجي أزواج (شطرين في السطر) وكل شطر يُحسب بيت؟

٤. التغيير في أول الشطر وآخره: هل نقبل الأشكال الفرعية (صفحة ١١) في آخر الشطر لأي بحر، ولا بس الأشكال المذكورة لكل بحر؟ وهل يجوز إن الصدور نفسها تخلط الشكل التام والشائع (مثل الهلالي: «مفاعيلن» في صدر و«مفاعِلن» في صدر ثاني)؟ وهل يجوز إن الصدور كلها على شكل والأعجاز كلها على شكل ثاني من نفس البحر؟

٥. الشيباني: في الكتيّب ثلاث «مفاعيلن» في الشطر، وفي ملخص سابق أربع. نعتمد الثلاث؟

٦. إذا آخر حرف في الشطر عليه حركة وما انكتب الإشباع، نحسبه ممدود (/0) ولا لازم ينكتب الإشباع؟

٧. البيت المثلوث (الونّة) والمربوع: نقارن كل جزء بنفس الجزء في باقي الأبيات (الأول مع الأول، والثاني مع الثاني...)؟ ووين القافية الملزمة فيهم؟

٨. حروف القافية (الروي، الوصل، الخروج، الردف، التأسيس، الدخيل): نفس تعريفها في الفصيح ولا لها استخدام خاص في النبطي؟

---

## 14. Owner decisions (3 Nov 2026) and open owner items

**Decided:**
- **R2** is confirmed as written in §5.
- **The 2s and 3s are dropped** (Bu Nasser does not prefer them), together with the divider rules and group exclusivity.
- **Consistency** is ṣadr with ṣadrs and ʿajuz with ʿajuz (Bu Nasser). No Pattern A/B.
- **The notes are registered as source `BN-NOTES-2026-11`.** Their example verses (pp.13–14) become baḥr-identification fixtures:
  - Each verse is transcribed verbatim with Bu Nasser's marks (L0).
  - The owner writes its L3 reading.
  - The owner checks each one against the PDF.
  - Only owner-confirmed rows are used as gold.
  - A fixture that does not match its named baḥr is a finding for Bu Nasser. The engine is never tuned to pass it.

**Open:**
- **Sixth basic taf'īlah (label only):** the notes underline مفعولاتْ, while the earlier list had فاعل. This has no effect on scanning.

---

## 15. Further reading (the expert's priority list, Nabati-related titles only) [BN-N p.15]

**Priority 1:**
- «الشعر النبطي في منطقة الخليج والجزيرة العربية» (غسان الحسن)
- «طواريق النبط» (ط٢، إبراهيم الخالدي)

**Also listed:**
- «الموسوعة النبطية الكاملة» (طلال السعيد)
- «الشعر النبطي: ذائقة الشعب وسلطة النص» (سعد الصويان)
- «الشعر الشعبي في نشأته وتطوره» (أحمد المدني)
- «كيف تنظم قصيدة» (فلاح منصور)

**Use:** these are candidates for knowledge extraction with book and section citations, and for the report's related work.
