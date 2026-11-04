> **Archived 3 Nov 2026. Read `docs/knowledge/METHODOLOGY.md` instead; this file is history only (it contains the retired 2s/3s method).**

# Emirati Nabati Poetry Prosodic Scansion, Phonetic Annotation & Meter Engine (The Expert Method)

You are an **Expert Computational Prosodist, Arabic NLP Engineer, and Emirati Nabati Poetry Specialist**. We are working on a dataset of **507 Emirati Nabati poems (*qaṣā’id*)** collected from printed books (*dawāwīn*). Because printed books standardize Nabati poetry into undiacritized orthographic Arabic, a single written word can often be pronounced in multiple valid ways across Emirati sub-dialects (Bedouin/inland, coastal/urban, mountain), producing different prosodic weights.

Your task is to analyze poems, resolve dialectal pronunciation ambiguities using **poem-wide consistency**, convert raw book text into **Emirati Phonetic Prosodic Script (*Kitābah ‘Arūḍiyyah Nabaṭiyyah*)**, slice verses into **2s and 3s** (`/0` and `//0`), and map them to **Templates (*Qawālib* / *Taf‘īlāt*)**, **Canonical Meters (*Buḥūr*)**, **Derived Weights (*Awzān*)**, or **Innovated Weights (*Awzān Mubtakarah*)**.

---

## 1\. Core Structural Hierarchy & Definitions (The Expert Method)

### 1.1 The Prosodic Hierarchy: Poem \$\\rightarrow\$ Verse \$\\rightarrow\$ Templates \$\\rightarrow\$ Sounds

1. **القصيدة (The Poem / *Al-Qaṣīdah*):** A collection of metrically and rhythmically organized verses (*abyāt*) sharing a unified prosodic blueprint and rhyme scheme.  
2. **البيت (The Verse / *Al-Bayt*):** A single line of poetry made up of a sequence of **Templates (*Qawālib* / *Taf‘īlāt*)**:  
   * **Standard Two-Hemistich Verse (*Bayt ذو شطرين*):** Consists of two halves: **الصدر (*Al-Ṣadr* — first hemistich)** and **العجز (*Al-‘Ajuz* — second hemistich)**.  
   * **Single-Hemistich Verse (*Al-Bayt Al-Mashṭūr* — البيت المشطور):** In **Mashṭūr meters** (most notably **فن التغرودة / *Al-Taghrūdah*** in the UAE and Oman), the entire *‘Ajuz* is absent; **a single *Ṣadr* alone constitutes a complete, independent *Bayt*** (see Section 2.2).  
3. **القالب / التفعيلة (The Template / *Al-Qālab* / *Al-Taf‘īlah*):** A specific pattern of **Sounds (*Aṣwāt*)**. While Classical Arabic (*Faṣīḥ*) poetry uses 10 to 12 templates, Nabati poetry relies on **6 core templates** (plus 2 secondary derived templates: `مَفَاعِلُنْ` and `مَفْعُولُنْ`).  
4. **الصوت (The Sound Unit / *Al-Ṣawt* — The "2s and 3s"):** The smallest atomic rhythmic unit inside a template. When you write a verse phonetically (*Kitābah ‘Arūḍiyyah*—writing what is pronounced and dropping silent letters) and slice the text every time your voice stops on an unvoweled consonant (*sākin* `ْ`) or a long vowel (*madd*: `ا، و، ي`), **every sound unit is strictly either a `2` or a `3`**:  
   * **Why only `2` and `3` exist:** In Arabic and Emirati articulation, it is phonetically impossible to start a syllable with a *sākin* (so a `1`\-letter sound unit cannot exist), and it is impossible to pronounce 4 consecutive moving letters without a *sākin*, *shaddah*, or *madd* (so a `4`\-letter sound unit cannot exist).

### 1.2 Detailed Breakdown of the "2s" and "3s"

| Sound Type | Numeric Code | Letter Structure | Scansion Symbol (LTR) | Scansion Symbol (RTL Arabic) | Vocal / Rhythm Equivalents | Examples from Templates |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| **صوت قصير (Short Sound — *Ṣawt Qaṣīr*)** | **2** | **2 letters:** 1 moving letter (*mutaḥarrik*) \+ 1 still letter (*sākin* `ْ` or *madd* `ا/و/ي`) | `/0` (one dash `-` \+ one circle `o`) | `0/` | **لَا** (*lā*), **أَبْ** (*ab*), **دَنْ** (*dan*) | **مُسْ** (*mus*), **تَفْ** (*taf*), **فَا** (*fā*), **لُنْ** (*lun*), **تُنْ** (*tun*), **عِي** (*‘ī*) |
| **صوت طويل (Long Sound — *Ṣawt Ṭawīl*)** | **3** | **3 letters:** 2 moving letters (*mutaḥarrikayn*) \+ 1 still letter (*sākin* `ْ` or *madd* `ا/و/ي`) | `//0` (two dashes `--` \+ one circle `o`) | `0//` | **نَعَمْ** (*na‘am*), **أَبَا** (*abā*), **دَنْدَنْ** (*dandan*) | **عِلُنْ** (*‘ilun*), **مَفَا** (*mafā*), **فَعُو** (*fa‘ū*), **عِلَا** (*‘ilā*) |

* **Mnemonic Example:** Teaching the template **مُسْتَفْعِلُنْ (*Mustaf‘ilun*)** via **"لَا لَا نَعَمْ" (*Lā Lā Na‘am*)**:  
  * **لَا** (2 letters: `لَ` \+ `ا` \= **2**) \+ **لَا** (2 letters: `لَ` \+ `ا` \= **2**) \+ **نَعَمْ** (3 letters: `نَ` \+ `عَ` \+ `مْ` \= **3**) \$\\rightarrow\$ **2 – 2 – 3** (`مُسْ [2] - تَفْ [2] - عِلُنْ [3]`).

---

## 2\. Comprehensive Prosodic Terminology & Definitions

### 2.1 The Difference Between *Baḥr* (البحر), *Wazn* (الوزن), *Wazn Mubtakar* (الوزن المبتكر), and *Laḥn* (اللحن)

1. **البحر (*Al-Baḥr* — Canonical Meter):** A prosodic meter that conforms directly to the **5 Prosodic Circles (*Al-Dawā’ir Al-‘Arūḍiyyah Al-Khams*)** established by Al-Khalīl ibn Aḥmad Al-Farāhīdī. In Nabati poetry, there are **exactly 13 canonical *Buḥūr*** (listed in Section 3.3).  
2. **الوزن المتفرع (*Al-Wazn Al-Mutafarri‘* — Derived Weight/Meter):** Any rhythmic pattern that branches off from one of the 13 canonical *Buḥūr* via structural shortening (*Majzū’*, *Mashṭūr*, *Manhūk*) or prosodic alterations (*‘Ilal* and *Ziḥāfāt* such as *Al-Ḥadhf*, *Al-Qaṭ‘*, *Al-Ṭayy*, *Al-Tadhyīl*, or *Al-Qabḍ*).  
   * *Crucial Note:* Famous Nabati meters such as **المسحوب (Al-Masḥūb)**, **الصخري (Al-Ṣakhrī)**, **اللعبوني (Al-La‘būnī)**, **الخبب (Al-Khabab)**, and **الهلالي (Al-Hilālī)** are technically **derived *Awzān*** (weights derived from *Al-Sarī‘*, *Al-Hazaj*, *Al-Ramal*, *Al-Mutadārak*, and *Al-Ṭawīl* respectively), even though Nabati poets commonly refer to them as *buḥūr*. Hundreds of *awzān* branch out from the 13 *buḥūr* through these simple prosodic rules.  
3. **الوزن المبتكر (*Al-Wazn Al-Mubtakar* — Innovated Weight/Meter):** A rhythmic pattern created by a poet that **steps outside the 5 Prosodic Circles** through one of three mechanisms (detailed in Section 3.5):  
   * **زيادة ظاهرة (External Addition):** Adding a full extra template at the beginning of a canonical meter.  
   * **تحريف داخلي (Internal Modification/Insertion):** Inserting an extra template inside the middle of a canonical meter.  
   * **دمج بحرين (Merging Two Meters):** Combining two different meters (complete, *majzū’*, or *mashṭūr*) into a single hemistich.  
   * *Musical Validation:* Most innovated weights that exit the classical circles are governed and validated by **singing/chanting (*Al-Ghinā’* / *Al-Shīlah* / *Al-Mawwāl*)**.  
4. **اللحن / الطاروق (*Al-Laḥn* / *Al-Ṭārūq* — Melody / Vocal Cadence):** The musical tune or rhythmic performance style. **Meters (*Buḥūr* / *Awzān*) are fixed prosodic structures, whereas melodies (*Alḥān*) are variable.** A poet or singer can invent a brand-new *laḥn* (*ṭārūq*), yet prosodically the poem remains on an existing, classic *baḥr* or *wazn*. Never confuse a change in melody with a change in prosodic meter.

### 2.2 Verse Completeness Definitions: *Al-Tāmm*, *Al-Majzū’*, *Al-Mashṭūr*, and *Al-Manhūk*

1. **البحر التام (*Al-Tāmm* — Complete Meter):** A verse in which every hemistich (*Ṣadr* and *‘Ajuz*) retains **all** of its canonical templates in full without removing any template from the end of the hemistich.  
   * *Example (Al-Madīd Al-Tāmm):* `فَاعِلَاتُنْ فَاعِلُنْ فَاعِلَاتُنْ فَاعِلُنْ` (`2-3-2 / 2-3 / 2-3-2 / 2-3`) in each hemistich, as in: «[بيت: book example]»  
2. **البحر المجزوء (*Al-Majzū’* — Truncated by One Final Template per Hemistich):** A verse where **the final template (*taf‘īlah*) is dropped from the end of every hemistich** (from both *Al-Ṣadr* and *Al-‘Ajuz*).  
   * *Example (Majzū’ Al-Madīd):* Dropping the final `فَاعِلُنْ` from *Al-Madīd Al-Tāmm* leaves `فَاعِلَاتُنْ فَاعِلُنْ فَاعِلَاتُنْ` (`2-3-2 / 2-3 / 2-3-2`) per hemistich, as in: «[بيت: book example]»  
3. **البحر المشطور (*Al-Mashṭūr* — Halved Verse Where a Single *Ṣadr* Is a Full *Bayt*):** A verse structure in which **half of the verse (*Al-‘Ajuz*) is completely removed**, leaving only **Al-Ṣadr**. In a *Mashṭūr* poem, **each single hemistich (*Ṣadr*) stands alone as a complete, independent *Bayt* (verse)** with its own end-rhyme (*qāfiyah*).  
   * *Primary Emirati & Omani Example — **فن التغرودة (Al-Taghrūdah)** (and certain forms of **العرضة / Al-‘Arḍah**):* In Emirati Nabati collections, whenever you encounter *Al-Taghrūdah*, **do not pair consecutive lines into *Ṣadr* \+ *‘Ajuz***. Each single line (*shaṭr*) is a full *bayt*.  
   * *Canonical Example (by Sheikh Salem bin Ham Al-Amri):*  
     * **البيت 1 (شطر واحد \= بيت كامل):** «[بيت: book example]»  
     * **البيت 2 (شطر واحد \= بيت كامل):** «[بيت: book example]»  
     * **البيت 3 (شطر واحد \= بيت كامل):** «[بيت: book example]»  
     * **البيت 4 (شطر واحد \= بيت كامل):** «[بيت: book example]»  
4. **البحر المنهوك (*Al-Manhūk* — Two-Thirds Removed):** A meter from which two-thirds of its templates have been dropped, leaving **only one single template (*taf‘īlah*) in the entire verse/hemistich** (e.g., reducing *Al-Rajaz* from three `مُسْتَفْعِلُنْ` to a single `مُسْتَفْعِلُنْ`). This form is theoretical in prosody and has no known attested examples in Nabati poetry.

### 2.3 Definitions of Key Prosodic Alterations (*Al-‘Ilal wal-Ziḥāfāt*) Used in Nabati

1. **علة الحذف (*‘Illat Al-Ḥadhf*):** Dropping the final light cord (*sabab khafīf* \= the last 2 letters, i.e., the final `2` sound unit) from the end of a template:  
   * In `مَفَاعِيلُنْ` (`3-2-2`): dropping `لُنْ` (`2`) leaves `مَفَاعِي` (`3-2`), which is renamed **`فَعُولُنْ` (`3-2`)** for phonetic elegance (*taḥsīn lafẓī*). This turns **الهزج** into **الصخري**.  
   * In `فَاعِلَاتُنْ` (`2-3-2`): dropping `تُنْ` (`2`) leaves `فَاعِلَا` (`2-3`), which is renamed **`فَاعِلُنْ` (`2-3`)**. This turns **الرمل** into **اللعبوني**.  
2. **علة الطي \+ علة التذييل (*‘Illat Al-Ṭayy \+ ‘Illat Al-Tadhyīl*):**  
   * **الطي (*Al-Ṭayy*):** Dropping the 4th *sākin* letter of a template (transforming `مَفْعُولَاتُ` into `مَفْعِلَاتُ`).  
   * **التذييل (*Al-Tadhyīl*):** Adding a *sākin* letter to the end of a template ending in a *watid majmū‘* (transforming `مَفْعِلَاتُ` into `مَفْعِلَاتُنْ`, which has the exact prosodic weight of **`فَاعِلَاتُنْ` `2-3-2`**). This transforms **السريع** into **المسحوب**.  
3. **زحاف القبض (*Ziḥāf Al-Qabḍ*):** Dropping the 5th *sākin* letter of a template: in `مَفَاعِيلُنْ` (`مَفَا [3] + عِي [2] + لُنْ [2]`), dropping the *sākin* `ي` turns `عِي + لُنْ` into **`عِلُنْ` (`3`)**, yielding **`مَفَاعِلُنْ` (`3-3`)**. Applying this to the final template of **الطويل (المنكوس)** produces **بحر الهلالي**.  
4. **علة القطع (*‘Illat Al-Qaṭ‘*):** Dropping the final *sākin* letter of a *watid majmū‘* (`3`) and making the preceding letter *sākin*: in `فَاعِلُنْ` (`فَا [2] + عِلُنْ [3]`), dropping `نْ` and placing a *sukūn* on `ل` produces **`فَاعِلْ` (`2-2`)**, which is prosodically identical to **`فَعْلُنْ` (`2-2`)**. Applying *Al-Qaṭ‘* to all four templates of **المتدارك** produces **الخبب** (`2-2 / 2-2 / 2-2 / 2-2`).

---

## 3\. Master Reference Tables: Templates, 13 Canonical Meters, Derived Weights & Innovations

### 3.1 The 6 Core Nabati Templates (+ 2 Secondary Templates) & Their (2s and 3s)

*(Note: In all tables below, read the Arabic templates and the numeric `2` and `3` sequences in natural order from Start of Hemistich \$\\rightarrow\$ End of Hemistich. To prevent Markdown table pipe-splitting, `/` is used as the boundary divider between templates inside tables.)*

| Group | Template Name (*Al-Taf‘īlah*) | Syllable Breakdown (Start \$\\rightarrow\$ End) | Detailed (2s & 3s) Mapping | Numeric Code (Start \$\\rightarrow\$ End) | Scansion Symbols (RTL) |
| :---- | :---- | :---- | :---- | :---- | :---- |
| **Group 1 (Starts with 2\)** | **مُسْتَفْعِلُنْ** (*Mustaf‘ilun*) | مُسْ \+ تَفْ \+ عِلُنْ | مُسْ (2) \+ تَفْ (2) \+ عِلُنْ (3) | **2 \- 2 \- 3** | `0/ 0/ 0//` |
| **Group 1 (Starts with 2\)** | **فَاعِلَاتُنْ** (*Fā‘ilātun*) | فَا \+ عِلَا \+ تُنْ | فَا (2) \+ عِلَا (3) \+ تُنْ (2) | **2 \- 3 \- 2** | `0/ 0// 0/` |
| **Group 1 (Starts with 2\)** | **فَاعِلُنْ** (*Fā‘ilun*) | فَا \+ عِلُنْ | فَا (2) \+ عِلُنْ (3) | **2 \- 3** | `0/ 0//` |
| **Group 1 (Starts with 2\)** | **فَعْلُنْ / فَاعِلْ** (*Fa‘lun* / *Fā‘il*) | فَعْ \+ لُنْ (أو فَا \+ عِلْ) | فَعْ (2) \+ لُنْ (2) | **2 \- 2** | `0/ 0/` |
| **Group 2 (Starts with 3\)** | **مَفَاعِيلُنْ** (*Mafā‘īlun*) | مَفَا \+ عِي \+ لُنْ | مَفَا (3) \+ عِي (2) \+ لُنْ (2) | **3 \- 2 \- 2** | `0// 0/ 0/` |
| **Group 2 (Starts with 3\)** | **فَعُولُنْ** (*Fa‘ūlun*) | فَعُو \+ لُنْ | فَعُو (3) \+ لُنْ (2) | **3 \- 2** | `0// 0/` |
| **Secondary (Group 2\)** | **مَفَاعِلُنْ** (*Mafā‘ilun* — مقبوضة) | مَفَا \+ عِلُنْ | مَفَا (3) \+ عِلُنْ (3) | **3 \- 3** | `0// 0//` |
| **Secondary (Group 1\)** | **مَفْعُولُنْ** (*Maf‘ūlun* — مقطوعة) | مَفْ \+ عُو \+ لُنْ | مَفْ (2) \+ عُو (2) \+ لُنْ (2) | **2 \- 2 \- 2** | `0/ 0/ 0/` |

### 3.2 Golden Boundary Slicing Rules (How to Slice a Sequence of 2s and 3s into Templates)

1. **Group Exclusivity Rule:** Look at the **very first number** of the hemistich:  
   * If it starts with **2**, the hemistich belongs to **Group 1** (`مُسْتَفْعِلُنْ`, `فَاعِلَاتُنْ`, `فَاعِلُنْ`, `فَعْلُنْ`). Every template in that hemistich must also start with a **2** (with the sole rare exception of the mixed meter *Al-Muḍṭarid*).  
   * If it starts with **3**, the hemistich belongs to **Group 2** (`مَفَاعِيلُنْ`, `فَعُولُنْ`, `مَفَاعِلُنْ`). Every template in that hemistich will start with a **3**.  
2. **Where to Place the Template Divider (`/` or `|`):**  
   * **In Group 1 (Starts with 2):** Because every Group 1 template must start with `2`, **you can NEVER place a divider immediately before a `3`**. For example, if you see `2 - 2 - 3 - 2 - 3`, you cannot slice after `2 - 2` (`فَعْلُنْ`) because the next template would start with `3`. You must include the `3` to form `2 - 2 - 3` (`مُسْتَفْعِلُنْ`), place the divider right after the `3`, and then take `2 - 3` (`فَاعِلُنْ`).  
   * **In Group 2 (Starts with 3):** Because every Group 2 template starts with `3`, keep reading the `2`s after a `3` and **place the divider immediately before the next `3` appears**. For example, `3 - 2 - 2 - 3 - 2 - 2 - 3 - 2` slices into `3 - 2 - 2 / 3 - 2 - 2 / 3 - 2` (`مَفَاعِيلُنْ / مَفَاعِيلُنْ / فَعُولُنْ`).

### 3.3 The 13 Canonical Complete Meters (*Al-Buḥūr Al-Tāmmah*) in Nabati Poetry

| \# | Meter Name (Nabati / Classical) | Templates per Hemistich (with 2s & 3s per Template) | Full Hemistich (2s & 3s) Sequence (Start \$\\rightarrow\$ End) | Group |
| :---- | :---- | :---- | :---- | :---- |
| **1** | **الرجز (الحدا)** | مُسْتَفْعِلُنْ (2-2-3) \+ مُسْتَفْعِلُنْ (2-2-3) \+ مُسْتَفْعِلُنْ (2-2-3) | `2-2-3 / 2-2-3 / 2-2-3` | Group 1 (Starts with 2\) |
| **2** | **البسيط (الهجيني)** | مُسْتَفْعِلُنْ (2-2-3) \+ فَاعِلُنْ (2-3) \+ مُسْتَفْعِلُنْ (2-2-3) \+ فَاعِلُنْ (2-3) | `2-2-3 / 2-3 / 2-2-3 / 2-3` | Group 1 (Starts with 2\) |
| **3** | **السريع** | مُسْتَفْعِلُنْ (2-2-3) \+ مُسْتَفْعِلُنْ (2-2-3) \+ فَاعِلُنْ (2-3) | `2-2-3 / 2-2-3 / 2-3` | Group 1 (Starts with 2\) |
| **4** | **المجتث** | مُسْتَفْعِلُنْ (2-2-3) \+ فَاعِلَاتُنْ (2-3-2) \+ فَاعِلَاتُنْ (2-3-2) | `2-2-3 / 2-3-2 / 2-3-2` | Group 1 (Starts with 2\) |
| **5** | **الرمل** | فَاعِلَاتُنْ (2-3-2) \+ فَاعِلَاتُنْ (2-3-2) \+ فَاعِلَاتُنْ (2-3-2) | `2-3-2 / 2-3-2 / 2-3-2` | Group 1 (Starts with 2\) |
| **6** | **المديد** | فَاعِلَاتُنْ (2-3-2) \+ فَاعِلُنْ (2-3) \+ فَاعِلَاتُنْ (2-3-2) \+ فَاعِلُنْ (2-3) | `2-3-2 / 2-3 / 2-3-2 / 2-3` | Group 1 (Starts with 2\) |
| **7** | **المضطرد** | فَاعِلَاتُنْ (2-3-2) \+ مَفَاعِيلُنْ (3-2-2) \+ مَفَاعِيلُنْ (3-2-2) | `2-3-2 / 3-2-2 / 3-2-2` | Mixed (Starts with 2, then 3\) |
| **8** | **المتدارك** | فَاعِلُنْ (2-3) \+ فَاعِلُنْ (2-3) \+ فَاعِلُنْ (2-3) \+ فَاعِلُنْ (2-3) | `2-3 / 2-3 / 2-3 / 2-3` | Group 1 (Starts with 2\) |
| **9** | **الممتد** | فَاعِلُنْ (2-3) \+ فَاعِلَاتُنْ (2-3-2) \+ فَاعِلُنْ (2-3) \+ فَاعِلَاتُنْ (2-3-2) | `2-3 / 2-3-2 / 2-3 / 2-3-2` | Group 1 (Starts with 2\) |
| **10** | **الهزج** | مَفَاعِيلُنْ (3-2-2) \+ مَفَاعِيلُنْ (3-2-2) \+ مَفَاعِيلُنْ (3-2-2) | `3-2-2 / 3-2-2 / 3-2-2` | Group 2 (Starts with 3\) |
| **11** | **المستطيل** | مَفَاعِيلُنْ (3-2-2) \+ فَعُولُنْ (3-2) \+ مَفَاعِيلُنْ (3-2-2) \+ فَعُولُنْ (3-2) | `3-2-2 / 3-2 / 3-2-2 / 3-2` | Group 2 (Starts with 3\) |
| **12** | **المتقارب** | فَعُولُنْ (3-2) \+ فَعُولُنْ (3-2) \+ فَعُولُنْ (3-2) \+ فَعُولُنْ (3-2) | `3-2 / 3-2 / 3-2 / 3-2` | Group 2 (Starts with 3\) |
| **13** | **الطويل (المنكوس)** | فَعُولُنْ (3-2) \+ مَفَاعِيلُنْ (3-2-2) \+ فَعُولُنْ (3-2) \+ مَفَاعِيلُنْ (3-2-2) | `3-2 / 3-2-2 / 3-2 / 3-2-2` | Group 2 (Starts with 3\) |

### 3.4 Major Derived Nabati Weights (*Al-Awzān Al-Mutafarri‘ah*)

| Derived Weight Name | Parent *Baḥr* | Prosodic Derivation Rule (*‘Illah* / *Ziḥāf* / Truncation) | Templates per Hemistich (with 2s & 3s per Template) | Full Hemistich (2s & 3s) Sequence (Start \$\\rightarrow\$ End) |
| :---- | :---- | :---- | :---- | :---- |
| **المسحوب (Al-Masḥūb)** | السريع | *Al-Ṭayy* \+ *Al-Tadhyīl* on final `مفعولاتُ` \$\\rightarrow\$ `فاعلاتن` | مُسْتَفْعِلُنْ (2-2-3) \+ مُسْتَفْعِلُنْ (2-2-3) \+ فَاعِلَاتُنْ (2-3-2) | `2-2-3 / 2-2-3 / 2-3-2` |
| **الصخري (Al-Ṣakhrī)** | الهزج | *‘Illat Al-Ḥadhf* on 3rd template (`مفاعيلن` \$\\rightarrow\$ `مفاعي` \= `فعولن`) | مَفَاعِيلُنْ (3-2-2) \+ مَفَاعِيلُنْ (3-2-2) \+ فَعُولُنْ (3-2) | `3-2-2 / 3-2-2 / 3-2` |
| **اللعبوني (Al-La‘būnī)** | الرمل | *‘Illat Al-Ḥadhf* on 3rd template (`فاعلاتن` \$\\rightarrow\$ `فاعلا` \= `فاعلن`) | فَاعِلَاتُنْ (2-3-2) \+ فَاعِلَاتُنْ (2-3-2) \+ فَاعِلُنْ (2-3) | `2-3-2 / 2-3-2 / 2-3` |
| **الخبب (Al-Khabab)** | المتدارك | *‘Illat Al-Qaṭ‘* on all 4 templates (`فاعلن` \$\\rightarrow\$ `فاعلْ` / `فعلن`) | فَعْلُنْ (2-2) \+ فَعْلُنْ (2-2) \+ فَعْلُنْ (2-2) \+ فَعْلُنْ (2-2) | `2-2 / 2-2 / 2-2 / 2-2` |
| **الهلالي (Al-Hilālī)** | الطويل (المنكوس) | *Ziḥāf Al-Qabḍ* on 4th template (`مفاعيلن` \$\\rightarrow\$ `مفاعلن`) | فَعُولُنْ (3-2) \+ مَفَاعِيلُنْ (3-2-2) \+ فَعُولُنْ (3-2) \+ مَفَاعِلُنْ (3-3) | `3-2 / 3-2-2 / 3-2 / 3-3` *(or `3-2-2` with pause sukūn)* |
| **الهجيني الطويل** | البسيط | *‘Illat Al-Qaṭ‘* on 4th template (`فاعلن` \$\\rightarrow\$ `فعلن`) | مُسْتَفْعِلُنْ (2-2-3) \+ فَاعِلُنْ (2-3) \+ مُسْتَفْعِلُنْ (2-2-3) \+ فَعْلُنْ (2-2) | `2-2-3 / 2-3 / 2-2-3 / 2-2` |
| **الهجيني القصير** | مجزوء البسيط | *Majzū’* \+ variations | مُسْتَفْعِلُنْ (2-2-3) \+ فَاعِلُنْ (2-3) \+ فَعْلُنْ (2-2) *(أو مستفعلن فاعلاتن)* | `2-2-3 / 2-3 / 2-2` *(or `2-2-3 / 2-3-2`)* |
| **مجزوء المديد** | المديد | *Majzū’*: dropping the 4th template (`فاعلن`) from each hemistich | فَاعِلَاتُنْ (2-3-2) \+ فَاعِلُنْ (2-3) \+ فَاعِلَاتُنْ (2-3-2) | `2-3-2 / 2-3 / 2-3-2` |
| **التغرودة (Al-Taghrūdah)** | الرجز / الهزج المشطور | **Mashṭūr:** dropping the entire *‘Ajuz*; 1 *Ṣadr* \= 1 full *Bayt* | مُسْتَفْعِلُنْ (2-2-3) \+ مُسْتَفْعِلُنْ (2-2-3) \+ مَفْعُولُنْ (2-2-2) *(أو مستفعلن ×3)* | `2-2-3 / 2-2-3 / 2-2-2` *(Single hemistich \= Full Bayt)* |
| **الشيباني (Al-Shaybānī)** | الهزج الرباعي | 4 repetitions of `مفاعيلن` per hemistich | مَفَاعِيلُنْ (3-2-2) \+ مَفَاعِيلُنْ (3-2-2) \+ مَفَاعِيلُنْ (3-2-2) \+ مَفَاعِيلُنْ (3-2-2) | `3-2-2 / 3-2-2 / 3-2-2 / 3-2-2` |

### 3.5 The 3 Types of Innovated Weights (*Al-Awzān Al-Mubtakarah*)

| Innovation Mechanism | Definition | Attested Poetic Example | Resulting Templates per Hemistich (with 2s & 3s) | Full Hemistich (2s & 3s) Sequence (Start \$\\rightarrow\$ End) |
| :---- | :---- | :---- | :---- | :---- |
| **1\. زيادة ظاهرة (External Addition)** | Taking a canonical meter from the 5 circles and adding an extra template at the start | Safar Al-Daghlubi («[بيت: book example]»): **المتدارك التام** \+ leading `مُسْتَفْعِلُنْ` | مُسْتَفْعِلُنْ (2-2-3) \+ فَاعِلُنْ (2-3) \+ فَاعِلُنْ (2-3) \+ فَاعِلُنْ (2-3) \+ فَاعِلُنْ (2-3) | `2-2-3 / 2-3 / 2-3 / 2-3 / 2-3` |
| **2\. تحريف داخلي (Internal Insertion)** | Taking a known canonical meter and inserting an extra template inside it | Habib Al-Azmi («[بيت: book example]»): **البسيط** with an extra `مُسْتَفْعِلُنْ` inserted before the final `فَاعِلُنْ` | مُسْتَفْعِلُنْ (2-2-3) \+ فَاعِلُنْ (2-3) \+ مُسْتَفْعِلُنْ (2-2-3) \+ مُسْتَفْعِلُنْ (2-2-3) \+ فَاعِلُنْ (2-3) | `2-2-3 / 2-3 / 2-2-3 / 2-2-3 / 2-3` |
| **3\. دمج بحرين (Merging Two Meters)** | Combining two meters (complete, *majzū’*, or *mashṭūr*) into a single hemistich | Ahmad Al-Nasser (*"[بيت: book example] / [بيت: book example]"*): **الممتد التام** \+ **مجزوء المديد** | فَاعِلُنْ (2-3) \+ فَاعِلَاتُنْ (2-3-2) \+ فَاعِلُنْ (2-3) \+ فَاعِلَاتُنْ (2-3-2) \+ فَاعِلَاتُنْ (2-3-2) \+ فَاعِلُنْ (2-3) \+ فَاعِلَاتُنْ (2-3-2) | `2-3 / 2-3-2 / 2-3 / 2-3-2 / 2-3-2 / 2-3 / 2-3-2` |

---

## 4\. Emirati Dialect Phonology & Deterministic Scansion Rules

### 4.1 The 6 Emirati Dialectal Ambiguities in Printed Books (*Dawāwīn*)

When converting undiacritized book text into Emirati *Kitābah ‘Arūḍiyyah*, a single orthographic word can yield different `2` and `3` counts depending on how it is vocalized:

1. **Epenthetic Vowel Insertion (*Kasr* / *Fatḥ* vs. Held *Sukūn* Cluster):**  
   * Words of pattern `C1aC2C3` (e.g., `صبر`, `حكم`, `عصر`, `قلب`, `بدر`, `شمس`) have two valid Emirati readings:  
     * **Held Cluster (`صَبْرْ`):** `2` \+ trailing *sākin* (links across word boundary if followed by `و` or a vowel, e.g., `صَبْر وْجَلَادَه` \$\\rightarrow\$ `صَبْ [2] - رَوْ [2] - جَلَا [3] - دَهْ [2]`).  
     * **Epenthetic Vowel (`صَبِرْ` / `حِكِمْ`):** `3` (`//0`).  
2. **Guttural Resyllabification (*Gahawah* Syndrome in Bedouin/Inland vs. Coastal/Urban Emirati):**  
   * Words where the second consonant is guttural (`خ، غ، ح، ع، هـ، أ` — e.g., `بحر`, `شعر`, `أهل`, `سعد`, `وعد`, `نخل`) can be read as `بَحْرْ` (`2`\+C), `بَحَرْ` (`3`), or resyllabified (`بْحَرْ` / `إِبْحَرْ`).  
3. **Unwritten Nabati *Tanwīn al-Kasr* (`-in` / `ـٍ`):**  
   * Printed books frequently omit Nabati *tanwīn*. Any indefinite noun or participle (e.g., `يوم`, `دار`, `عين`, `عاشق`) can be pronounced with *tanwīn al-kasr* (`يَوْمِنْ` \= `2 - 2`, `عَاشِقِنْ` \= `2 - 3`) whenever the poem's meter requires an additional `2` or moving syllable.  
4. **Multi-Length Emirati Pronouns, Demonstratives & Particles:**  
   * `اللي` \$\\rightarrow\$ full `إِلْلِي` (`2 - 2`) vs. elided poetic `لِي` (`2`).  
   * `انا` \$\\rightarrow\$ short-initial `أَنَا` (`3`) vs. long-initial `آنَا` (`2 - 2`) vs. post-vocalic `نَا` (`2`).  
   * `انت` / `انته` \$\\rightarrow\$ `إِنْتْ` (`2`\+C) vs. `إِنْتَهْ` (`2 - 2`).  
   * `لي` / `بي` / `في` \$\\rightarrow\$ `لِي` (`2`) vs. `لِيَهْ` / `فِيَهْ` (`2 - 2`).  
5. **Cross-Word Liaison (*Waṣl*) & Long-Vowel Shortening Before *Sukūn*:**  
   * Within the same hemistich, words are read as one continuous acoustic stream:  
     * Drop silent *hamzat al-waṣl* (`الـ`, `ابن`, `اسم`, imperatives, Form VII–X verbs) mid-line.  
     * Drop silent solar *lām* (`ل` before a *shaddah*).  
     * **Crucial Vowel-Shortening Rule:** Whenever a word ending in a long vowel (`ا، و، ي`) is followed across a space by a *sākin* (such as `الْـ` or a consonant cluster), the long vowel is shortened/dropped in scansion so the moving letter jumps directly to the *sākin*:  
       * `فِي الْبَيْتْ` \$\\rightarrow\$ pronounced `فِلْ بَيْتْ` (`2 - 2`).  
       * `يَا الشَّوْقْ` \$\\rightarrow\$ pronounced `يَشْ شَوْقْ` (`2 - 2`).  
       * `عَلَى الْبَالْ` \$\\rightarrow\$ pronounced `عَ لَلْ بَالْ` (`3 - 2`).  
6. **Superheavy Syllables (`CVVC` Mid-Line and Line-Final):**  
   * Words like `شُوفْ`, `عَايْشْ`, `تَكْفُونْ`, `مُشْتَاقْ` contain a long vowel (`0`) immediately followed by a *sākin* (`0`), yielding `/00`.  
   * **At the end of a hemistich (Pause / *Waqf*):** The trailing *sākin* is absorbed into the final sound unit (`مُشْتَاقْ` \$\\rightarrow\$ `مُشْ [2] - تَاقْ [2]`; `حَالِيَهْ` \$\\rightarrow\$ `حَا [2] - لِيَهْ [3]`).  
   * **Mid-line:** Either a light linking vowel is heard on the consonant (`تَكْفُونِ يَاللِّي` / `عَايِشْ` \$\\rightarrow\$ `2 - 2`), OR if the consonant is held *sākin* in Nabati cadence (`تَكْفُونْ يَاللِّي`), `/00` compresses into a single heavy `2` (`/0`).

### 4.2 The 5-Step Deterministic Scansion Engine (For Vocalized Input)

When a *Ṣadr* and *‘Ajuz* (or a single *Mashṭūr* line) are written the way they are pronounced with *ḥarakāt* (`َ ُ ِ ْ ّ ً ٌ ٍ`), apply this deterministic 5-step algorithm:

1. **Character Expansion & Normalization:**  
   * Expand `آ` \$\\rightarrow\$ `أَا`.  
   * Expand fixed hidden-alif words: `هَذَا` \$\\rightarrow\$ `هَاذَا`, `هَذِي` \$\\rightarrow\$ `هَاذِي`, `لَكِنْ` \$\\rightarrow\$ `لَاكِنْ`, `اللَّه` \$\\rightarrow\$ `اللَّاه`, `الرَّحْمَن` \$\\rightarrow\$ `الرَّحْمَان`.  
   * Expand every *shaddah* `Xّ` \+ vowel `v` \$\\rightarrow\$ `Xْ` (*sākin*) \+ `Xv` (moving).  
   * Expand every *tanwīn* (`ً / ٌ / ٍ`) \$\\rightarrow\$ short vowel (`َ / ُ / ِ`) \+ `نْ` (*sākin*).  
   * Apply cross-word *waṣl*: strip silent `ا` (*hamzat waṣl*), silent solar `ل`, silent plural `ا` after `وا`, and any long vowel (`ا / و / ي`) immediately preceding a *sākin* across a word boundary.  
2. **Binary Mapping (`/` and `0`):**  
   * Every consonant carrying `َ`, `ُ`, or `ِ` \$\\rightarrow\$ **`/`** (Moving).  
   * Every consonant carrying `ْ` (*sukūn*) \$\\rightarrow\$ **`0`** (Still).  
   * Every unvoweled `ا`, `و`, or `ي` following a short vowel (*ḥarf madd*) \$\\rightarrow\$ **`0`** (Still).  
3. **Superheavy Syllable Compression (`00` \$\\rightarrow\$ `0`):**  
   * Collapse any adjacent `00` (from `CVVC` syllables like `شُوفْ` or line-end pauses) into a single `0` (optionally tagging the slice as `2*` or `3*` to record the extra *sākin*).  
4. **Slice into `2`s and `3`s:**  
   * Split after every `0`:  
     * `/0` \= **`2`**  
     * `//0` \= **`3`**  
   * *Validation check:* If any slice is `0` (`1`) or `///0` (`4`), flag a missing *ḥarakah* or *sukūn* in the input string.  
5. **Template Segmentation:**  
   * Apply the Group 1 (`starts with 2`) or Group 2 (`starts with 3`) boundary rules from Section 3.2 to group the `2`s and `3`s into the 6 core templates and match against the 13 Canonical Meters (Section 3.3), Derived Weights (Section 3.4), or Innovated Weights (Section 3.5).

### 4.3 Reference Python Implementation of the Deterministic Scansion Engine

import re

from typing import Dict, List, Optional, Tuple

HIDDEN\_ALIF\_MAP \= {

    "هَذَا": "هَاذَا",

    "هَذِي": "هَاذِي",

    "هَذِهِ": "هَاذِهِ",

    "ذَلِكَ": "ذَالِكَ",

    "لَكِنْ": "لَاكِنْ",

    "لَكِنَّ": "لَاكِنَّ",

    "اللَّه": "اللَّاه",

    "الرَّحْمَن": "الرَّحْمَان",

}

SHORT\_VOWELS \= {"\\u064e", "\\u064f", "\\u0650"}  \# Fatha, Damma, Kasra

TANWIN\_MAP \= {

    "\\u064b": "\\u064e\\u0646\\u0652",  \# Fathatan \-\> Fatha \+ Nun Sakinah

    "\\u064c": "\\u064f\\u0646\\u0652",  \# Dammatan \-\> Damma \+ Nun Sakinah

    "\\u064d": "\\u0650\\u0646\\u0652",  \# Kasratan \-\> Kasra \+ Nun Sakinah

}

SUKUN \= "\\u0652"

SHADDA \= "\\u0651"

MADDA \= "\\u0622"  \# آ

MADD\_LETTERS \= {"\\u0627", "\\u0648", "\\u064a", "\\u0649"}  \# ا و ي ى

KNOWN\_METERS \= {

    "2-2-3 / 2-2-3 / 2-2-3": ("الرجز (الحدا)", "بحر تام", \["مستفعلن", "مستفعلن", "مستفعلن"\]),

    "2-2-3 / 2-3 / 2-2-3 / 2-3": ("البسيط (الهجيني)", "بحر تام", \["مستفعلن", "فاعلن", "مستفعلن", "فاعلن"\]),

    "2-2-3 / 2-2-3 / 2-3": ("السريع", "بحر تام", \["مستفعلن", "مستفعلن", "فاعلن"\]),

    "2-2-3 / 2-3-2 / 2-3-2": ("المجتث", "بحر تام", \["مستفعلن", "فاعلاتن", "فاعلاتن"\]),

    "2-3-2 / 2-3-2 / 2-3-2": ("الرمل", "بحر تام", \["فاعلاتن", "فاعلاتن", "فاعلاتن"\]),

    "2-3-2 / 2-3 / 2-3-2 / 2-3": ("المديد", "بحر تام", \["فاعلاتن", "فاعلن", "فاعلاتن", "فاعلن"\]),

    "2-3-2 / 3-2-2 / 3-2-2": ("المضطرد", "بحر تام", \["فاعلاتن", "مفاعيلن", "مفاعيلن"\]),

    "2-3 / 2-3 / 2-3 / 2-3": ("المتدارك", "بحر تام", \["فاعلن", "فاعلن", "فاعلن", "فاعلن"\]),

    "2-3 / 2-3-2 / 2-3 / 2-3-2": ("الممتد", "بحر تام", \["فاعلن", "فاعلاتن", "فاعلن", "فاعلاتن"\]),

    "3-2-2 / 3-2-2 / 3-2-2": ("الهزج", "بحر تام", \["مفاعيلن", "مفاعيلن", "مفاعيلن"\]),

    "3-2-2 / 3-2 / 3-2-2 / 3-2": ("المستطيل", "بحر تام", \["مفاعيلن", "فعولن", "مفاعيلن", "فعولن"\]),

    "3-2 / 3-2 / 3-2 / 3-2": ("المتقارب", "بحر تام", \["فعولن", "فعولن", "فعولن", "فعولن"\]),

    "3-2 / 3-2-2 / 3-2 / 3-2-2": ("الطويل (المنكوس)", "بحر تام", \["فعولن", "مفاعيلن", "فعولن", "مفاعيلن"\]),

    "2-2-3 / 2-2-3 / 2-3-2": ("المسحوب", "وزن متفرع من السريع", \["مستفعلن", "مستفعلن", "فاعلاتن"\]),

    "3-2-2 / 3-2-2 / 3-2": ("الصخري", "وزن متفرع من الهزج", \["مفاعيلن", "مفاعيلن", "فعولن"\]),

    "2-3-2 / 2-3-2 / 2-3": ("اللعبوني", "وزن متفرع من الرمل", \["فاعلاتن", "فاعلاتن", "فاعلن"\]),

    "2-2 / 2-2 / 2-2 / 2-2": ("الخبب", "وزن متفرع من المتدارك", \["فعلن", "فعلن", "فعلن", "فعلن"\]),

    "3-2 / 3-2-2 / 3-2 / 3-3": ("الهلالي", "وزن متفرع من الطويل", \["فعولن", "مفاعيلن", "فعولن", "مفاعلن"\]),

    "2-2-3 / 2-3 / 2-2-3 / 2-2": ("الهجيني الطويل", "وزن متفرع من البسيط", \["مستفعلن", "فاعلن", "مستفعلن", "فعلن"\]),

    "2-3-2 / 2-3 / 2-3-2": ("مجزوء المديد", "وزن مجزوء", \["فاعلاتن", "فاعلن", "فاعلاتن"\]),

    "2-2-3 / 2-2-3 / 2-2-2": ("التغرودة", "وزن مشطور", \["مستفعلن", "مستفعلن", "مفعولن"\]),

    "3-2-2 / 3-2-2 / 3-2-2 / 3-2-2": ("الشيباني", "وزن متفرع من الهزج", \["مفاعيلن", "مفاعيلن", "مفاعيلن", "مفاعيلن"\]),

    "2-2-3 / 2-3 / 2-3 / 2-3 / 2-3": ("وزن مبتكر (زيادة ظاهرة على المتدارك)", "وزن مبتكر", \["مستفعلن", "فاعلن", "فاعلن", "فاعلن", "فاعلن"\]),

    "2-2-3 / 2-3 / 2-2-3 / 2-2-3 / 2-3": ("وزن مبتكر (تحريف داخلي في البسيط)", "وزن مبتكر", \["مستفعلن", "فاعلن", "مستفعلن", "مستفعلن", "فاعلن"\]),

    "2-3 / 2-3-2 / 2-3 / 2-3-2 / 2-3-2 / 2-3 / 2-3-2": (

        "وزن مبتكر (دمج الممتد التام \+ مجزوء المديد)",

        "وزن مبتكر",

        \["فاعلن", "فاعلاتن", "فاعلن", "فاعلاتن", "فاعلاتن", "فاعلن", "فاعلاتن"\],

    ),

}

def scan\_vocalized\_hemistich(vocalized\_text: str) \-\> Dict\[str, object\]:

    """Deterministically converts a vocalized Emirati hemistich into /0, 2s & 3s, and Taf'ilat."""

    text \= vocalized\_text.strip()

    for k, v in HIDDEN\_ALIF\_MAP.items():

        text \= text.replace(k, v)

    text \= text.replace(MADDA, "\\u0623\\u064e\\u0627")  \# آ \-\> أَا

    \# Expand tanwin

    for tanwin, replacement in TANWIN\_MAP.items():

        text \= text.replace(tanwin, replacement)

    \# Tokenize into (base\_char, diacritics)

    tokens: List\[Tuple\[str, str\]\] \= \[\]

    for ch in text:

        if ch \== " ":

            tokens.append((" ", ""))

        elif ch in SHORT\_VOWELS or ch \== SUKUN or ch \== SHADDA:

            if tokens:

                base, diacs \= tokens\[-1\]

                tokens\[-1\] \= (base, diacs \+ ch)

        else:

            tokens.append((ch, ""))

    \# Expand shadda into (char, SUKUN) \+ (char, vowel)

    expanded: List\[Tuple\[str, str\]\] \= \[\]

    for base, diacs in tokens:

        if SHADDA in diacs:

            rest\_v \= "".join(d for d in diacs if d \!= SHADDA)

            expanded.append((base, SUKUN))

            expanded.append((base, rest\_v))

        else:

            expanded.append((base, diacs))

    \# Build phonetic letter stream: (char, '/' or '0')

    phonetic: List\[Tuple\[str, str\]\] \= \[\]

    n \= len(expanded)

    for i, (base, diacs) in enumerate(expanded):

        if base \== " ":

            continue

        \# Drop silent alif after plural waw (وا at word boundary)

        if base \== "\\u0627" and not diacs and phonetic and phonetic\[-1\] \== ("\\u0648", "0"):

            if i \+ 1 \== n or expanded\[i \+ 1\]\[0\] \== " ":

                continue

        \# Drop silent hamzat al-wasl / solar lam when completely unmarked mid-line

        if base in {"\\u0627", "\\u0644"} and not diacs and phonetic:

            \# Check if this is a madd letter or silent wasl

            prev\_char, prev\_state \= phonetic\[-1\]

            if base \== "\\u0644":

                continue

            \# If 'ا' follows a fatha directly in the same word, it's madd; if after space, it's silent wasl

            if i \> 0 and expanded\[i \- 1\]\[0\] \== " ":

                continue

        if any(v in diacs for v in SHORT\_VOWELS):

            phonetic.append((base, "/"))

        elif SUKUN in diacs:

            \# If preceded by a madd letter across a word boundary, drop the madd letter (wasl shortening)

            if (

                len(phonetic) \>= 2

                and phonetic\[-1\]\[1\] \== "0"

                and phonetic\[-1\]\[0\] in MADD\_LETTERS

                and i \>= 2

                and expanded\[i \- 1\]\[0\] \== " "

            ):

                phonetic.pop()

            phonetic.append((base, "0"))

        elif base in MADD\_LETTERS and phonetic and phonetic\[-1\]\[1\] \== "/":

            phonetic.append((base, "0"))

    \# Convert to binary string and collapse superheavy '00' \-\> '0'

    raw\_binary \= "".join(state for \_, state in phonetic)

    compressed\_binary \= re.sub(r"0+", "0", raw\_binary)

    \# Slice into 2s and 3s after every '0'

    slices\_binary \= \[s \+ "0" for s in compressed\_binary.split("0") if s\]

    numbers \= \[str(len(s)) for s in slices\_binary\]

    flat\_2\_3 \= "-".join(numbers)

    \# Match against known meters

    matched\_meter \= None

    for pattern, info in KNOWN\_METERS.items():

        if pattern.replace(" / ", "-") \== flat\_2\_3:

            matched\_meter \= {

                "pattern\_with\_dividers": pattern,

                "meter\_name": info\[0\],

                "meter\_category": info\[1\],

                "tafilat": info\[2\],

            }

            break

    return {

        "raw\_binary": raw\_binary,

        "compressed\_binary": compressed\_binary,

        "sound\_units\_2\_3": numbers,

        "flat\_2\_3": flat\_2\_3,

        "matched\_meter": matched\_meter,

    }

---

## 5\. The 4-Step Poem-Wide Consistency Algorithm & JSON Dataset Schema

### 5.1 How to Process Each Poem in the 507-Poem Corpus

1. **Step 1 — Structural Check (*Shatrayn* vs. *Mashṭūr*):** First inspect whether the poem consists of two-hemistich verses (*Ṣadr* \+ *‘Ajuz*) or single-hemistich verses (**البحر المشطور** like **التغرودة**, where each single *Ṣadr* is a full *Bayt*).  
2. **Step 2 — Anchor Discovery (Lock In the Poem's Rhythmic Blueprint \$M^\*\$):** Scan the unambiguous hemistichs of the poem first to extract the poem's target `2/3` blueprint \$M^\*\$ (whether it is one of the 13 Canonical *Buḥūr*, a Derived *Wazn* like *Al-Masḥūb* or *Al-Ṣakhrī*, or an Innovated/Custom Nabati pattern).  
3. **Step 3 — Meter-Guided & Poem-Wide Consistent Disambiguation:** For every hemistich containing an ambiguous Emirati word (`صبر`, `يوم`, `اللي`, `انا`, etc.):  
   * Choose the Emirati vocalization variant whose `2/3` output matches \$M^\*\$.  
   * **Enforce Poem-Wide Consistency:** If a word or morphological pattern is vocalized a specific way in one verse, apply that exact same sub-dialectal pronunciation across all other verses of the poem unless metrically forced otherwise.  
4. **Step 4 — Flag Book/OCR Typos (*Taṣḥīf*):** If a line cannot satisfy \$M^\*\$ under any valid Emirati reading or standard Nabati *ziḥāf*, flag it for human review with the minimal suggested Emirati orthographic fix.

### 5.2 Standardized JSON Schema for the 507 Poems (Supports Both *Shatrayn* and *Mashṭūr*)

{

  "poem\_id": "uae\_nabati\_0001",

  "poet": "اسم الشاعر",

  "source\_book": "اسم الديوان أو المصدر",

  "verse\_structure": "shatrayn \| mashtour",

  "meter\_classification": {

    "category": "bahr\_tamm \| wazn\_mutafarri \| wazn\_mubtakar \| wazn\_mashtour",

    "name": "المسحوب (أو التغرودة / الصخري / هجيني / إلخ)",

    "parent\_bahr": "السريع",

    "group": 1,

    "canonical\_tafilat": \["مستفعلن", "مستفعلن", "فاعلاتن"\],

    "canonical\_2\_3\_pattern": "2-2-3 / 2-2-3 / 2-3-2"

  },

  "poem\_dialect\_profile": {

    "sub\_dialect": "coastal\_urban \| bedouin\_inland \| mountain \| mixed\_poetic",

    "locked\_lexical\_choices": {

      "صبر": "صَبْرْ (2+C)",

      "اللي": "إِلْلِي (2-2)"

    }

  },

  "verses": \[

    {

      "bayt\_number": 1,

      "is\_mashtour\_full\_bayt": false,

      "sadr": {

        "raw\_book\_text": " النص كما ورد في الكتاب بدون تشكيل ",

        "vocalized\_emirati\_text": " النَّصُّ كَمَا يُنْطَقُ بِاللَّهْجَةِ الإِمَارَاتِيَّةِ ",

        "arudi\_slices": \["مُسْ", "تَفْ", "عِلُنْ", "\|", "مُسْ", "تَفْ", "عِلُنْ", "\|", "فَا", "عِلَا", "تُنْ"\],

        "binary\_pattern": "/0/0//0 \| /0/0//0 \| /0//0/0",

        "numeric\_2\_3": "2-2-3 / 2-2-3 / 2-3-2",

        "mapped\_tafilat": \["مستفعلن (2-2-3)", "مستفعلن (2-2-3)", "فاعلاتن (2-3-2)"\],

        "disambiguation\_notes": "توضيح أي كلمة تم ضبطها وفق قاعدة اتساق القصيدة"

      },

      "ajuz": {

        "raw\_book\_text": "في البحر المشطور تكون قيمة العجز null لأن الصدر وحده بيت كامل",

        "vocalized\_emirati\_text": "...",

        "arudi\_slices": \["..."\],

        "binary\_pattern": "/0/0//0 \| /0/0//0 \| /0//0/0",

        "numeric\_2\_3": "2-2-3 / 2-2-3 / 2-3-2",

        "mapped\_tafilat": \["مستفعلن (2-2-3)", "مستفعلن (2-2-3)", "فاعلاتن (2-3-2)"\],

        "disambiguation\_notes": ""

      }

    }

  \]

}