> **Archived 3 Nov 2026. Read `docs/knowledge/METHODOLOGY.md` instead; this file is history only (it contains the retired 2s/3s method).**

# CLAUDE.md — Emirati Nabati Poetry Prosodic Scansion, Phonetic Annotation & Meter Engine (The Expert Method)

> **Where this conflicts with `EXPERT_RULES_v3.md` (Expert Rules v3.1, 3 Nov 2026), v3 wins.** The 2s/3s layer, the divider rules, group exclusivity and Pattern A/B were removed on 3 Nov 2026 (docs/expert-rulings.md; ADR-0007). Scanning is now: letter states → Khalīlī `/` `0` string → R1/R2/F1 → asbāb and awtād → baḥr templates, with every ṣadr checked against the poem's ṣadrs and every ʿajuz against its ʿajuz. The templates below were converted mechanically from the old 2/3 notation (2 → `/0`, 3 → `//0`) and re-checked against R1/R2 and the v3 §7 labels.

**Changelog**
- 3 Nov 2026: reconciled with Expert Rules v3.1. Removed §1.2 (2s and 3s), §3.2 (divider rules, group exclusivity), the 2/3 engine (§4.2 steps 3–5, §4.3) and the Pattern A/B-style blueprint in §5. Templates now given as Khalīlī strings. الشيباني is ×3, المنكوس is defined by its rhyme structure, اللعبوني has a template (v3 §8.4). No مفاعي / مستف labels. الخبب is فعْلن `/0/0` (never فَعِلن `///0`, forbidden by R1). Older text kept where it does not conflict. The backup of the previous version is `data/backup/NABATI_METERS_GUIDELINE_20261103.md`.

You are an **Expert Computational Prosodist, Arabic NLP Engineer, and Emirati Nabati Poetry Specialist**. We are working on a dataset of **507 Emirati Nabati poems (*qaṣā’id*)** collected from printed books (*dawāwīn*). Because printed books standardize Nabati poetry into undiacritized orthographic Arabic, a single written word can often be pronounced in multiple valid ways across Emirati sub-dialects (Bedouin/inland, coastal/urban, mountain), producing different prosodic weights.

## 1. Core Structural Hierarchy & Definitions (The Expert Method)

### 1.1 The Prosodic Hierarchy: Poem -> Verse -> Templates -> Sounds
1. **القصيدة (The Poem / *Al-Qaṣīdah*):** A collection of metrically and rhythmically organized verses (*abyāt*) sharing a unified prosodic blueprint and rhyme scheme.
2. **البيت (The Verse / *Al-Bayt*):** A single line of poetry made up of a sequence of **Templates (*Qawālib* / *Taf‘īlāt*)**:
   * **Standard Two-Hemistich Verse (*Bayt ذو شطرين*):** Consists of two halves: **الصدر (*Al-Ṣadr* — first hemistich)** and **العجز (*Al-‘Ajuz* — second hemistich)**.
   * **Single-Hemistich Verse (*Al-Bayt Al-Mashṭūr* — البيت المشطور):** In **Mashṭūr meters** (most notably **فن التغرودة / *Al-Taghrūdah*** in the UAE and Oman), the entire *‘Ajuz* is absent; **a single *Ṣadr* alone constitutes a complete, independent *Bayt*** (see Section 2.2).
3. **القالب / التفعيلة (The Template / *Al-Qālab* / *Al-Taf‘īlah*):** A specific pattern of moving and still letters, given as a Khalīlī string (v3 §7). Nabati poetry has 6 basic taf‘īlāt and 15 derived forms (v3 §7.1–7.2); مفاعي and مستف are removed (v3 §7.3).
4. **الأسباب والأوتاد (Asbāb and awtād — v3 §6):** The units a taf‘īlah is read as: سبب خفيف `/0`, وتد مجموع `//0`, السبب المذال `/00`, and the rest of the list in v3 §6. Two rules are hard (R1, R2): never more than two moving letters in a row (`///` never occurs), and two sākins meet only at the end of a word or the end of a shaṭr.

## 2. Comprehensive Prosodic Terminology & Definitions

### 2.1 The Difference Between *Baḥr* (البحر), *Wazn* (الوزن), *Wazn Mubtakar* (الوزن المبتكر), and *Laḥn* (اللحن)

1. **البحر (*Al-Baḥr* — Canonical Meter):**
   A prosodic meter that conforms directly to the **5 Prosodic Circles (*Al-Dawā’ir Al-‘Arūḍiyyah Al-Khams*)** established by Al-Khalīl ibn Aḥmad Al-Farāhīdī. In Nabati poetry, there are **exactly 13 canonical *Buḥūr*** (listed in Section 3.3).
2. **الوزن المتفرع (*Al-Wazn Al-Mutafarri‘* — Derived Weight/Meter):**
   Any rhythmic pattern that branches off from one of the 13 canonical *Buḥūr* via structural shortening (*Majzū’*, *Mashṭūr*, *Manhūk*) or prosodic alterations (*‘Ilal* and *Ziḥāfāt* such as *Al-Ḥadhf*, *Al-Qaṭ‘*, *Al-Ṭayy*, *Al-Tadhyīl*, or *Al-Qabḍ*).
   * *Crucial Note:* Famous Nabati meters such as **المسحوب (Al-Masḥūb)**, **الصخري (Al-Ṣakhrī)**, **اللعبوني (Al-La‘būnī)**, **الخبب (Al-Khabab)** (فعْلن `/0/0`; never فَعِلن `///0`, which R1 forbids), and **الهلالي (Al-Hilālī)** are technically **derived *Awzān*** (weights derived from *Al-Sarī‘*, *Al-Hazaj*, *Al-Ramal*, *Al-Mutadārak*, and *Al-Ṭawīl* respectively), even though Nabati poets commonly refer to them as *buḥūr*. Hundreds of *awzān* branch out from the 13 *buḥūr* through these simple prosodic rules.
3. **الوزن المبتكر (*Al-Wazn Al-Mubtakar* — Innovated Weight/Meter):**
   A rhythmic pattern created by a poet that **steps outside the 5 Prosodic Circles** through one of three mechanisms (detailed in Section 3.5):
   * **زيادة ظاهرة (External Addition):** Adding a full extra template at the beginning of a canonical meter.
   * **تحريف داخلي (Internal Modification/Insertion):** Inserting an extra template inside the middle of a canonical meter.
   * **دمج بحرين (Merging Two Meters):** Combining two different meters (complete, *majzū’*, or *mashṭūr*) into a single hemistich.
   * *Musical Validation:* Most innovated weights that exit the classical circles are governed and validated by **singing/chanting (*Al-Ghinā’* / *Al-Shīlah* / *Al-Mawwāl*)**.
4. **اللحن / الطاروق (*Al-Laḥn* / *Al-Ṭārūq* — Melody / Vocal Cadence):**
   The musical tune or rhythmic performance style. **Meters (*Buḥūr* / *Awzān*) are fixed prosodic structures, whereas melodies (*Alḥān*) are variable.** A poet or singer can invent a brand-new *laḥn* (*ṭārūq*), yet prosodically the poem remains on an existing, classic *baḥr* or *wazn*. Never confuse a change in melody with a change in prosodic meter.

### 2.2 Verse Completeness Definitions: *Al-Tāmm*, *Al-Majzū’*, *Al-Mashṭūr*, and *Al-Manhūk*

1. **البحر التام (*Al-Tāmm* — Complete Meter):**
   A verse in which every hemistich (*Ṣadr* and *‘Ajuz*) retains **all** of its canonical templates in full without removing any template from the end of the hemistich.
   * *Example (Al-Madīd Al-Tāmm):* `فَاعِلَاتُنْ فَاعِلُنْ فَاعِلَاتُنْ فَاعِلُنْ` (`/0//0/0 /0//0 /0//0/0 /0//0`) in each hemistich, as in:
     «[بيت: book example, الأصل في data/backup]»
2. **البحر المجزوء (*Al-Majzū’* — Truncated by One Final Template per Hemistich):**
   A verse where **the final template (*taf‘īlah*) is dropped from the end of every hemistich** (from both *Al-Ṣadr* and *Al-‘Ajuz*).
   * *Example (Majzū’ Al-Madīd):* Dropping the final `فَاعِلُنْ` from *Al-Madīd Al-Tāmm* leaves `فَاعِلَاتُنْ فَاعِلُنْ فَاعِلَاتُنْ` (`/0//0/0 /0//0 /0//0/0`) per hemistich, as in:
     «[بيت: book example, الأصل في data/backup]»
3. **البحر المشطور (*Al-Mashṭūr* — Halved Verse Where a Single *Ṣadr* Is a Full *Bayt*):**
   A verse structure in which **half of the verse (*Al-‘Ajuz*) is completely removed**, leaving only **Al-Ṣadr**. In a *Mashṭūr* poem, **each single hemistich (*Ṣadr*) stands alone as a complete, independent *Bayt* (verse)** with its own end-rhyme (*qāfiyah*).
   * *Primary Emirati & Omani Example — **فن التغرودة (Al-Taghrūdah)** (and certain forms of **العرضة / Al-‘Arḍah**):*
     In Emirati Nabati collections, whenever you encounter *Al-Taghrūdah*, **do not pair consecutive lines into *Ṣadr* + *‘Ajuz***. Each single line (*shaṭr*) is a full *bayt*.
   * *Canonical Example (by Sheikh Salem bin Ham Al-Amri):*
     * **البيت 1 (شطر واحد = بيت كامل):** «[بيت: book example 1]»
     * **البيت 2 (شطر واحد = بيت كامل):** «[بيت: book example 2]»
     * **البيت 3 (شطر واحد = بيت كامل):** «[بيت: book example 3]»
     * **البيت 4 (شطر واحد = بيت كامل):** «[بيت: book example 4]»
4. **البحر المنهوك (*Al-Manhūk* — Two-Thirds Removed):**
   A meter from which two-thirds of its templates have been dropped, leaving **only one single template (*taf‘īlah*) in the entire verse/hemistich** (e.g., reducing *Al-Rajaz* from three `مُسْتَفْعِلُنْ` to a single `مُسْتَفْعِلُنْ`). This form is theoretical in prosody and has no known attested examples in Nabati poetry.

### 2.3 Definitions of Key Prosodic Alterations (*Al-‘Ilal wal-Ziḥāfāt*) Used in Nabati

1. **علة الحذف (*‘Illat Al-Ḥadhf*):**
   Dropping the final light cord (*sabab khafīf* = the last two symbols `/0`) from the end of a template:
   * In `مَفَاعِيلُنْ` (`//0/0/0`): dropping `لُنْ` (`/0`) leaves `//0/0`, which is **`فَعُولُنْ`** (v3 §7.3: the label مفاعي was removed). This turns **الهزج** into **الصخري**.
   * In `فَاعِلَاتُنْ` (`/0//0/0`): dropping `تُنْ` (`/0`) leaves `فَاعِلَا` (`/0//0`), which is renamed **`فَاعِلُنْ` (`/0//0`)**. This turns **الرمل** into **اللعبوني**.
2. **علة الطي + علة التذييل (*‘Illat Al-Ṭayy + ‘Illat Al-Tadhyīl*):**
   * **الطي (*Al-Ṭayy*):** Dropping the 4th *sākin* letter of a template (transforming `مَفْعُولَاتُ` into `مَفْعِلَاتُ`).
   * **التذييل (*Al-Tadhyīl*):** Adding a *sākin* letter to the end of a template ending in a *watid majmū‘* (transforming `مَفْعِلَاتُ` into `مَفْعِلَاتُنْ`, which has the exact prosodic weight of **`فَاعِلَاتُنْ` `/0//0/0`**). This transforms **السريع** into **المسحوب**.
3. **زحاف القبض (*Ziḥāf Al-Qabḍ*):**
   Dropping the 5th *sākin* letter of a template: in `مَفَاعِيلُنْ` (`مَفَا (//0) + عِي (/0) + لُنْ (/0)`), dropping the *sākin* `ي` turns `عِي + لُنْ` into **`عِلُنْ` (`//0`)**, yielding **`مَفَاعِلُنْ` (`//0//0`)**. Applying this to the final template of **الطويل (المنكوس)** produces **بحر الهلالي**.
4. **علة القطع (*‘Illat Al-Qaṭ‘*):**
   Dropping the final *sākin* letter of a *watid majmū‘* (`//0`) and making the preceding letter *sākin*: in `فَاعِلُنْ` (`فَا (/0) + عِلُنْ (//0)`), dropping `نْ` and placing a *sukūn* on `ل` produces **`فَاعِلْ` (`/0/0`)**, which is prosodically identical to **`فَعْلُنْ` (`/0/0`)**. Applying *Al-Qaṭ‘* to all four templates of **المتدارك** produces **الخبب** (`/0/0 /0/0 /0/0 /0/0`).

## 3. Master Reference Tables: Templates, 13 Canonical Meters, Derived Weights & Innovations
### 3.1 The basic Nabati templates
See `EXPERT_RULES_v3.md` §7 for the six basic and fifteen derived taf‘īlāt with their Khalīlī strings and units, and §8.2 for the named buḥūr.

| Template | Khalīlī |
| :--- | :--- |
| مُسْتَفْعِلُنْ | `/0/0//0` |
| فَاعِلَاتُنْ | `/0//0/0` |
| فَاعِلُنْ | `/0//0` |
| فَعُولُنْ | `//0/0` |
| مَفَاعِيلُنْ | `//0/0/0` |
| مَفْعُولَاتْ | `/0/0/00` |
| مُتَفْعِلُنْ (مَفَاعِلُنْ in الهلالي) | `//0//0` |
| مُسْتَفْعِلْ | `/0/0/0` |
| فَعْلُنْ / فَاعِلْ | `/0/0` |

### 3.2 (removed) Divider rules and group exclusivity
Removed on 3 Nov 2026: the expert does not prefer the 2/3 method. A template is found by matching the Khalīlī string of the shaṭr against the baḥr's templates (v3 §11 S4–S6).

### 3.3 The 13 Canonical Complete Meters (*Al-Buḥūr Al-Tāmmah*) in Nabati Poetry

| # | Meter Name (Nabati / Classical) | Templates per Hemistich (Khalīlī per template) | Full hemistich (Khalīlī, start -> end) |
| :--- | :--- | :--- | :--- |
| **1** | **الرجز (الحدا)** | مُسْتَفْعِلُنْ (/0/0//0) + مُسْتَفْعِلُنْ (/0/0//0) + مُسْتَفْعِلُنْ (/0/0//0) | `/0/0//0 /0/0//0 /0/0//0` |
| **2** | **البسيط (الهجيني)** | مُسْتَفْعِلُنْ (/0/0//0) + فَاعِلُنْ (/0//0) + مُسْتَفْعِلُنْ (/0/0//0) + فَاعِلُنْ (/0//0) | `/0/0//0 /0//0 /0/0//0 /0//0` |
| **3** | **السريع** | مُسْتَفْعِلُنْ (/0/0//0) + مُسْتَفْعِلُنْ (/0/0//0) + فَاعِلُنْ (/0//0) | `/0/0//0 /0/0//0 /0//0` |
| **4** | **المجتث** | مُسْتَفْعِلُنْ (/0/0//0) + فَاعِلَاتُنْ (/0//0/0) + فَاعِلَاتُنْ (/0//0/0) | `/0/0//0 /0//0/0 /0//0/0` |
| **5** | **الرمل** | فَاعِلَاتُنْ (/0//0/0) + فَاعِلَاتُنْ (/0//0/0) + فَاعِلَاتُنْ (/0//0/0) | `/0//0/0 /0//0/0 /0//0/0` |
| **6** | **المديد** | فَاعِلَاتُنْ (/0//0/0) + فَاعِلُنْ (/0//0) + فَاعِلَاتُنْ (/0//0/0) + فَاعِلُنْ (/0//0) | `/0//0/0 /0//0 /0//0/0 /0//0` |
| **7** | **المضطرد** | فَاعِلَاتُنْ (/0//0/0) + مَفَاعِيلُنْ (//0/0/0) + مَفَاعِيلُنْ (//0/0/0) | `/0//0/0 //0/0/0 //0/0/0` |
| **8** | **المتدارك** | فَاعِلُنْ (/0//0) + فَاعِلُنْ (/0//0) + فَاعِلُنْ (/0//0) + فَاعِلُنْ (/0//0) | `/0//0 /0//0 /0//0 /0//0` |
| **9** | **الممتد** | فَاعِلُنْ (/0//0) + فَاعِلَاتُنْ (/0//0/0) + فَاعِلُنْ (/0//0) + فَاعِلَاتُنْ (/0//0/0) | `/0//0 /0//0/0 /0//0 /0//0/0` |
| **10** | **الهزج** | مَفَاعِيلُنْ (//0/0/0) + مَفَاعِيلُنْ (//0/0/0) + مَفَاعِيلُنْ (//0/0/0) | `//0/0/0 //0/0/0 //0/0/0` |
| **11** | **المستطيل** | مَفَاعِيلُنْ (//0/0/0) + فَعُولُنْ (//0/0) + مَفَاعِيلُنْ (//0/0/0) + فَعُولُنْ (//0/0) | `//0/0/0 //0/0 //0/0/0 //0/0` |
| **12** | **المتقارب** | فَعُولُنْ (//0/0) + فَعُولُنْ (//0/0) + فَعُولُنْ (//0/0) + فَعُولُنْ (//0/0) | `//0/0 //0/0 //0/0 //0/0` |
| **13** | **الطويل (المنكوس)** | فَعُولُنْ (//0/0) + مَفَاعِيلُنْ (//0/0/0) + فَعُولُنْ (//0/0) + مَفَاعِيلُنْ (//0/0/0) | `//0/0 //0/0/0 //0/0 //0/0/0` |

### 3.4 Major Derived Nabati Weights (*Al-Awzān Al-Mutafarri‘ah*)

| Derived Weight Name | Parent *Baḥr* | Prosodic Derivation Rule (*‘Illah* / *Ziḥāf* / Truncation) | Templates per Hemistich (Khalīlī per template) | Full hemistich (Khalīlī, start -> end) |
| :--- | :--- | :--- | :--- | :--- |
| **المسحوب (Al-Masḥūb)** | السريع | *Al-Ṭayy* + *Al-Tadhyīl* on final `مفعولاتُ` -> `فاعلاتن` | مُسْتَفْعِلُنْ (/0/0//0) + مُسْتَفْعِلُنْ (/0/0//0) + فَاعِلَاتُنْ (/0//0/0) | `/0/0//0 /0/0//0 /0//0/0` |
| **الصخري (Al-Ṣakhrī)** | الهزج | *‘Illat Al-Ḥadhf* on 3rd template (`مفاعيلن` -> `فعولن` (same rhythm; the label مفاعي is removed, v3 §7.3)) | مَفَاعِيلُنْ (//0/0/0) + مَفَاعِيلُنْ (//0/0/0) + فَعُولُنْ (//0/0) | `//0/0/0 //0/0/0 //0/0` |
| **اللعبوني (Al-La‘būnī)** | الرمل | *‘Illat Al-Ḥadhf* on 3rd template (`فاعلاتن` -> `فاعلا` = `فاعلن`) | فَاعِلَاتُنْ (/0//0/0) + فَاعِلَاتُنْ (/0//0/0) + فَاعِلُنْ (/0//0) | `/0//0/0 /0//0/0 /0//0` |
| **الخبب (Al-Khabab)** (فعْلن `/0/0`; never فَعِلن `///0`, which R1 forbids) | المتدارك | *‘Illat Al-Qaṭ‘* on all 4 templates (`فاعلن` -> `فعْلن` `/0/0`) | فَعْلُنْ (/0/0) + فَعْلُنْ (/0/0) + فَعْلُنْ (/0/0) + فَعْلُنْ (/0/0) | `/0/0 /0/0 /0/0 /0/0` |
| **الهلالي (Al-Hilālī)** | الطويل (المنكوس) | *Ziḥāf Al-Qabḍ* on 4th template (`مفاعيلن` -> `مفاعلن`) | فَعُولُنْ (//0/0) + مَفَاعِيلُنْ (//0/0/0) + فَعُولُنْ (//0/0) + مُتَفْعِلُنْ (//0//0) (written مفاعِلن in the Hilālī) | `//0/0 //0/0/0 //0/0 //0//0` *(or `//0/0/0` with pause sukūn)* |
| **الهجيني الطويل** | البسيط | *‘Illat Al-Qaṭ‘* on 4th template (`فاعلن` -> `فعلن`) | مُسْتَفْعِلُنْ (/0/0//0) + فَاعِلُنْ (/0//0) + مُسْتَفْعِلُنْ (/0/0//0) + فَعْلُنْ (/0/0) | `/0/0//0 /0//0 /0/0//0 /0/0` |
| **الهجيني القصير** | مجزوء البسيط | *Majzū’* + variations | مُسْتَفْعِلُنْ (/0/0//0) + فَاعِلُنْ (/0//0) + فَعْلُنْ (/0/0) *(أو مستفعلن فاعلاتن)* | `/0/0//0 /0//0 /0/0` *(or `/0/0//0 /0//0/0`)* |
| **مجزوء المديد** | المديد | *Majzū’*: dropping the 4th template (`فاعلن`) from each hemistich | فَاعِلَاتُنْ (/0//0/0) + فَاعِلُنْ (/0//0) + فَاعِلَاتُنْ (/0//0/0) | `/0//0/0 /0//0 /0//0/0` |
| **التغرودة (Al-Taghrūdah)** | الرجز / الهزج المشطور | **Mashṭūr:** dropping the entire *‘Ajuz*; 1 *Ṣadr* = 1 full *Bayt* | مُسْتَفْعِلُنْ (/0/0//0) + مُسْتَفْعِلُنْ (/0/0//0) + مُسْتَفْعِلْ (/0/0/0) *(أو مستفعلن ×3)* | `/0/0//0 /0/0//0 /0/0/0` *(Single hemistich = Full Bayt)* |
| **الشيباني / اللويحاني (Al-Shaybānī)** | الهزج | 3 repetitions of `مفاعيلن` per hemistich (v3 §8.4: ×3, not ×4) | مَفَاعِيلُنْ (//0/0/0) + مَفَاعِيلُنْ (//0/0/0) + مَفَاعِيلُنْ (//0/0/0) | `//0/0/0 //0/0/0 //0/0/0` |

### 3.5 The 3 Types of Innovated Weights (*Al-Awzān Al-Mubtakarah*)

| Innovation Mechanism | Definition | Attested Poetic Example | Resulting Templates per Hemistich (Khalīlī) | Full hemistich (Khalīlī, start -> end) |
| :--- | :--- | :--- | :--- | :--- |
| **1. زيادة ظاهرة (External Addition)** | Taking a canonical meter from the 5 circles and adding an extra template at the start | Safar Al-Daghlubi («[بيت: book example]»): **المتدارك التام** + leading `مُسْتَفْعِلُنْ` | مُسْتَفْعِلُنْ (/0/0//0) + فَاعِلُنْ (/0//0) + فَاعِلُنْ (/0//0) + فَاعِلُنْ (/0//0) + فَاعِلُنْ (/0//0) | `/0/0//0 /0//0 /0//0 /0//0 /0//0` |
| **2. تحريف داخلي (Internal Insertion)** | Taking a known canonical meter and inserting an extra template inside it | Habib Al-Azmi («[بيت: book example]»): **البسيط** with an extra `مُسْتَفْعِلُنْ` inserted before the final `فَاعِلُنْ` | مُسْتَفْعِلُنْ (/0/0//0) + فَاعِلُنْ (/0//0) + مُسْتَفْعِلُنْ (/0/0//0) + مُسْتَفْعِلُنْ (/0/0//0) + فَاعِلُنْ (/0//0) | `/0/0//0 /0//0 /0/0//0 /0/0//0 /0//0` |
| **3. دمج بحرين (Merging Two Meters)** | Combining two meters (complete, *majzū’*, or *mashṭūr*) into a single hemistich | Ahmad Al-Nasser («[بيت: book example]»): **الممتد التام** + **مجزوء المديد** | فَاعِلُنْ (/0//0) + فَاعِلَاتُنْ (/0//0/0) + فَاعِلُنْ (/0//0) + فَاعِلَاتُنْ (/0//0/0) + فَاعِلَاتُنْ (/0//0/0) + فَاعِلُنْ (/0//0) + فَاعِلَاتُنْ (/0//0/0) | `/0//0 /0//0/0 /0//0 /0//0/0 /0//0/0 /0//0 /0//0/0` |

## 4. Emirati Dialect Phonology & Deterministic Scansion Rules

### 4.1 The 6 Emirati Dialectal Ambiguities in Printed Books (*Dawāwīn*)
When converting undiacritized book text into Emirati *Kitābah ‘Arūḍiyyah*, a single orthographic word can yield different Khalīlī strings depending on how it is vocalized:

1. **Epenthetic Vowel Insertion (*Kasr* / *Fatḥ* vs. Held *Sukūn* Cluster):**
   * Words of pattern `C1aC2C3` (e.g., `صبر`, `حكم`, `عصر`, `قلب`, `بدر`, `شمس`) have two valid Emirati readings:
     * **Held Cluster (`صَبْرْ`):** `/0` + trailing *sākin* (links across word boundary if followed by `و` or a vowel, e.g., `صَبْر وْجَلَادَه` -> `/0 /0 //0 /0`).
     * **Epenthetic Vowel (`صَبِرْ` / `حِكِمْ`):** `//0`.
2. **Guttural Resyllabification (*Gahawah* Syndrome in Bedouin/Inland vs. Coastal/Urban Emirati):**
   * Words where the second consonant is guttural (`خ، غ، ح، ع، هـ، أ` — e.g., `بحر`, `شعر`, `أهل`, `سعد`, `وعد`, `نخل`) can be read as `بَحْرْ` (`/0` + cluster), `بَحَرْ` (`//0`), or resyllabified (`بْحَرْ` / `إِبْحَرْ`).
3. **Unwritten Nabati *Tanwīn al-Kasr* (`-in` / `ـٍ`):**
   * Printed books frequently omit Nabati *tanwīn*. Any indefinite noun or participle (e.g., `يوم`, `دار`, `عين`, `عاشق`) can be pronounced with *tanwīn al-kasr* (`يَوْمِنْ` = `/0/0`, `عَاشِقِنْ` = `/0//0`) whenever the poem's meter requires an additional moving syllable.
4. **Multi-Length Emirati Pronouns, Demonstratives & Particles:**
   * `اللي` -> full `إِلْلِي` (`/0/0`) vs. elided poetic `لِي` (`/0`).
   * `انا` -> short-initial `أَنَا` (`//0`) vs. long-initial `آنَا` (`/0/0`) vs. post-vocalic `نَا` (`/0`).
   * `انت` / `انته` -> `إِنْتْ` (`/0` + cluster) vs. `إِنْتَهْ` (`/0/0`).
   * `لي` / `بي` / `في` -> `لِي` (`/0`) vs. `لِيَهْ` / `فِيَهْ` (`/0/0`).
5. **Cross-Word Liaison (*Waṣl*) & Long-Vowel Shortening Before *Sukūn*:**
   * Within the same hemistich, words are read as one continuous acoustic stream:
     * Drop silent *hamzat al-waṣl* (`الـ`, `ابن`, `اسم`, imperatives, Form VII–X verbs) mid-line.
     * Drop silent solar *lām* (`ل` before a *shaddah*).
     * **Crucial Vowel-Shortening Rule:** Whenever a word ending in a long vowel (`ا، و، ي`) is followed across a space by a *sākin* (such as `الْـ` or a consonant cluster), the long vowel is shortened/dropped in scansion so the moving letter jumps directly to the *sākin*:
       * `فِي الْبَيْتْ` -> pronounced `فِلْ بَيْتْ` (`/0/0`).
       * `يَا الشَّوْقْ` -> pronounced `يَشْ شَوْقْ` (`/0/0`).
       * `عَلَى الْبَالْ` -> pronounced `عَ لَلْ بَالْ` (`//0/0`).
6. **Superheavy Syllables (`CVVC` Mid-Line and Line-Final):**
   * Words like `شُوفْ`, `عَايْشْ`, `تَكْفُونْ`, `مُشْتَاقْ` contain a long vowel (`0`) immediately followed by a *sākin* (`0`), yielding `/00`.
   * **At the end of a hemistich (Pause / *Waqf*):** The trailing *sākin* is absorbed into the final sound unit (`مُشْتَاقْ` -> `/0 /0`; `حَالِيَهْ` -> `/0 //0`).
   * **Mid-line:** Either a light linking vowel is heard on the consonant (`تَكْفُونِ يَاللِّي` / `عَايِشْ` -> `/0/0`), OR if the consonant is held *sākin* in Nabati cadence (`تَكْفُونْ يَاللِّي`), `/00` compresses into a single heavy `2` (`/0`).

### 4.2 The 5-Step Deterministic Scansion Engine (For Vocalized Input)
### 4.2 Scanning (v3.1)
Apply the algorithm in `EXPERT_RULES_v3.md` §11 (S0–S10): letter states (§4) → Khalīlī string with a per-symbol map → hard checks R1/R2/F1 (flags for the owner, never edits) → template library → consistency classes (ṣadr, ʿajuz; mashṭūr is one class) → baḥr naming (shared templates by rhyme structure and bayt form, §8.3) → line verdict against the class reference.

Steps 3–5 of the earlier engine (compressing `00`, slicing into 2s and 3s, group boundary rules) are removed. `00` is not compressed: it is either an R2-valid ending or a flag.

### 4.3 (removed) Reference Python implementation
The old reference implementation scanned into 2s and 3s and was removed with that layer. The engine lives in `src/emirati_poetry/` and follows `EXPERT_RULES_v3.md` §11; the old code is kept in `legacy/` for history only.

## 5. Poem-wide consistency (v3.1)
1. **Structure:** ṣadr + ʿajuz, mashṭūr (one class: all shaṭrs), or mathlūth / marbūʿ (one class per part position; open question to the expert).
2. **Class references:** for each class, the most frequent Khalīlī string among lines with no open rule flag.
3. **Naming:** match the references against the templates; shared templates are decided by rhyme structure and bayt form (v3 §8.3); a consistent pattern with no match is a valid custom pattern.
4. **Verdict:** a line equal to its class reference is سليم; anything else is a كسر candidate, mapped to L0 character spans; a one-letter print fix is a خطأ طباعي candidate, logged and never applied.
5. **Poem-wide dialect consistency** of the owner's readings is the owner's decision; the engine never edits a reading (rule zero).

There is no Pattern A/B and no `numeric_2_3` or `pattern` field. The output schema is in `EXPERT_RULES_v3.md` §12.
