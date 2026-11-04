> **Archived 3 Nov 2026. Read `docs/knowledge/METHODOLOGY.md` instead; this file is history only (it contains the retired 2s/3s method).**

# Nabati (Emirati) Poetry: Rules Stated in the Books

Learning guide for the poetry NLP/capstone project. Sources are the UTF-8 dumps in `/tmp/claude-0/eml/txt/`, plus OCR pages of the Al-Majidi book in `/tmp/claude-0/eml/majr/`, `maj3/`, `maj4/` (added in section 4).
Abbreviations: **S1** = دراسة تحليلية١.docx.txt (main source); **S2** = دراسة تحليلية٢.docx.txt (poem anthology, headings only); **I1/I2/I3** = inner 1/2/3.docx.txt. Line numbers are the dump's line numbers.

## 1. Intro: why these rules matter

S1 is a critical study of Sheikh Zayed's verse. It treats Nabati as a system of its own that borrows Khalil's vocabulary. It is the only source with explicit technical rules. I1-I3 are essayistic (aesthetics and philosophy) and give almost no prosodic rules, apart from a few descriptions of المشاكاة. The Bin Tannaf and Bin Mitrif dumps contain verse only. The Al-Majidi PDF has an unreadable text layer, so a plain grep found nothing. After OCR it does state rules and terminology (section 4). It also labels each edited poem with its rhyme letter, meter and verse count.

| Rule area | Project task it feeds |
|---|---|
| Bayt = sadr + ajuz, with a rhyme in each hemistich | Hemistich splitting; detecting rhyme in both halves |
| Rawi, mutlaq/muqayyad, radf, sinad, ikfa', ibdal | Rhyme (rawi) extraction and rhyme-scheme classification |
| Bahr names (الردح، الونة، السجع، السامر، الصخري، التغرودة، المسحوب، الهلالي) | Meter classification; the labels are Emirati, not Khalilian |
| Zihaf, khazm, sakt-ha', two-sukun rule | Scansion tolerance; the meter classifier must not be strict |
| Poem-type and exchange labels (مشاكاة، مجاراة، رد، تغرودة) | Genre and exchange-form labels |
| Dialect and lexicon effects of rhyme and meter | Lexicon and normalisation (spelling, pronunciation) |

## 2. Rules by topic

### 2.1 Bayt, sadr, ajuz, and the "muzammama" versus "muhmala" split
- **Nabati rhymes both hemistichs (مضمومة).** The Emirati qasida "began" as **مضمومة**: a rhyme for each hemistich. **مهملة** (rhyme in the ajuz only) is called rare.
  > «بدأت مضمومة أي أنها تلزم قافية لكل شطر ولم تكن مهملة (تلتزم بقافية العجز فقط) إلا نادراً» (S1:1500)
  Use: default assumption is two rhyme words per bayt (sadr-final and ajuz-final). Flag muhmala as a rare class.
- **The two rhymes are distinct systems.** The sadr rhyme is kept strictly, while the ajuz rhyme carries the license. The poet "relies on two rhymes in one bayt".
  > «التزام الشاعر بقوافي الصدر وعدم ورود تجاوزات وإجازات، وهذا ما تفتقـده القصيـدة المهملـة» (S1:1637)
  > «الشاعر الشعبي الذي يعتمد على قافيتين في البيت الواحد» (S1:1595)
  Use: store rawi and radf separately for sadr and ajuz (`sadr_rhyme`, `ajuz_rhyme`). Do not assume they are identical.
- **Hemistichs need not be equal.** The book says a poet may be "not bound to complete meter units nor to equal hemistichs".
  > «غير ملزم بوحدات وزنية كاملة، ولا بتساوي شطري قصيدته» (S1:2863)
  Use: never reject a bayt because its halves differ in length. An editor added a filler (إتباع) to equalise halves in one poem (S1:~2740).
- **Hemistich-final rhyme names: ناعشة and قارعة.** S1 uses "القارعة أو الناعشة" for the rhyme that closes a hemistich (S1:2329), and says they recur in adjacent lines of muzammama poems (S1:4083). It also compares their sound (S1:4190). S1 does not say which is sadr and which is ajuz, but the Al-Majidi book supplies the terminology: القافية = «القارعة» (pl. قوارع), and sadr = «الشد», ajuz = «القفل» (section 4, item 4.1). It does not map ناعشة to either half.
- **Multi-hemistich forms.** المثلوثة has three rhyme positions per bayt and المربوعة has four. In the muthallatha the first two rhymes carry no pause, and "the final rhyme" is the resting point.
  > «لقافية الشطر الأول والثاني في المثلوثة أي مرتكز للتوقف في سياق الكلام بعكس القافية الأخيرة» (S1:1683)
  Use: allow a `n_hemistichs` field of 2, 3 or 4, not only 2.

### 2.2 Qafiya and rawi
- **Definition.** Khalil's definition is quoted: the rhyme runs from the last sukun to the previous sukun, with the vowel before it.
  > «من آخر ساكن في البيت الشعري إلى أول ساكن يليه مع الحركة التي قبل الساكن» (S1:1468)
  Use: implement the rhyme span this way, but on the dialectal pronunciation and not on the classical spelling.
- **The poet keeps the rawi.** Zayed "always keeps the rawi" (S1:1525). Any change is a deliberate, meaningful choice.
  > «يلتزم بحرف الروي دائما» (S1:1525)
  Use: a rawi change inside a poem is a flag (possibly a topic shift), not a parser error.
- **The rhyme is phonetic, not orthographic or grammatical.**
  > «القافية في الأدب الشعبي لفظية غير نحوية» (S1:1729)
  The **majra** (vowel of the free rawi) need not follow grammar. Nabati keeps the vowel of the letter after the rawi regardless of grammatical "errors". The classical faults iqwa' and israf are therefore not treated as faults.
  Use: do not run a classical i'rab check. Compare rhyme by sound.
- **Ikfa' and near-rhyme letters.** S1 says the merging of similar rawi letters (س/ص, ن/م) is a classical licence. The Nabati poet "follows his pronunciation and not the dictionaries". Example: (غمّض) is pronounced غمظّ, because the Emirati dialect pronounces ض as ظ (S1:1505).
  Use: rhyme matching needs a dialect-aware letter-equivalence table (ض/ظ first) and must not rely on the spelled letter.

### 2.3 Qafiya types
- **Muqayyada versus mutlaqa (by the rawi's movement).**
  > «القافية المقيدة رويها ساكن، والقافية المطلقة رويها متحرك» (S1:1560)
  The example bayt has a sadr that is muqayyad (المغرب / يطرب) and an ajuz that is mutlaq (طيبه / ترتيبه). Two muqayyad rhymes in one bayt are called rare (S1:1565): «وقلما نلاحظ القصائد المضمومة بقافيتين مقيدتين في البيت الواحد».
  Use: a feature `rawi_state` (`quiescent`/`voweled`), recorded per hemistich.
- **Radf.**
  > «الردف هو حرف المد الذي قبل الروي مباشرة» (S1:1600)
  Example: the sadr rhymes are radf with و and the ajuz with ا. This is called a deliberate contrast.
  Use: `radf_letter` (و/ا/ي/none) per hemistich.
- **Sinad.** S1 defines it loosely as a variation before the rawi.
  > «الإسناد هو اختلاف الحروف والحركات التي تسبق حرف الروي» (S1:1573)
  The example shows the vowel before the rawi shifting with each topic change (كسرة → فتحة → كسرة). In the ajuz rhymes a fatha/kasra alternation is treated as sinad, while the sadr rhymes stay sound (S1:1607).
  Use: `pre_rawi_vowel` per hemistich. A change in this feature between lines is a possible topic-shift signal.
- **Ibdal.** Replacing a rawi letter by another that fits.
  > «الإبدال هو تبديل حرف الروي بحرف آخر يوافق القافية» (S1:1515)
  The example is «الثعالي وأرانيها» for ثعالب/أرانب, used as a riddle (لغز). Zayed is said not to use it, but he allows himself a rawi change to suit the poem (S1:1525).
- **Mutamakkina versus ghayr mutamakkina.**
  > «القافية المتمكنة يتطلبها معنى البيت ولا يتم المعنى إلا بوجودها» (S1:1545)
  Use: a semantic label (rhyme word required by meaning or filler). It can be approximated by checking whether deleting the rhyme word leaves the sentence incomplete. S1:1690 gives a case where the sadr rhyme completes the meaning and the ajuz rhyme is a dependent phrase.
- **Rhyme in the opening.** S1 remarks on a poem whose opening repeats the sadr rhyme without a gap (S1:1650), read as deliberate care for rhyme in the matla'.

### 2.4 Wazn, buhur, zihaf and "tawafuq al-bunya"
- **Basis.** Meter is one of the pillars of the Nabati poem, and its criteria "do not differ from Khalil's prosody in relying on the short and long syllable".
  > «لا تختلف معاييره عن عروض الخليل من حيث اعتمادها المقطع القصير والمقطع الطويل» (S1:2566)
  Use: scansion can use a short/long syllable model with Emirati names on top.
- **Named Emirati meters and the classical meter each is compared to** (S1:2643-2872):

| Nabati name | Pattern given | Compared to |
|---|---|---|
| الردح | مستفعلن مستفعلن فا / فاع | السريع (S1:2643) |
| الونة | مستفعلن فاعلاتن (nine forms counted for one poet, S1:2683) | فرع من المجتث (S1:2665) |
| السجع (also "ونة الردح", "ردح واقف") | فاعلاتن فاعلاتن فا / فاع | a subtype of الردح (S1:2722) |
| السامر | فاعلاتن x6 | not compared (S1:~2750) |
| الصخري | مفاعيلن with فعولن at the end | الوافر (S1:2761) |
| التغرودة | مستفعلن مستفعلن مستفعل (S1:2773) | not compared |
| المسحوب | مستفعلن مستفعلن فاعلاتن | not compared (S1:2793) |
| الهلالي | as المسحوب plus a long syllable ending each hemistich (S1:2806) | الطويل (S1:2872) |

  > «هذا البحر يشبه البحر الطويل في الفصحى وهو البحر الهلالي القديم القريب من النثر» (S1:2872)
  Use: use these Emirati labels as the meter classes. Record the Khalilian analogue as a secondary field. The books say the resemblance is partial: e.g. الردح differs from السريع in the ضرب and عروض.
- **Zihaf and licences.** Khabn is given for الونة (S1:2683). The book also describes:
  - a small unit (مستفعل / متفعل / مستف) inserted mid-bayt in the muthallatha (S1:2685);
  - the ضرب changing across lines within one poem (فاعلات → فعلات, S1:2694);
  - «الفاصل الزمني» (the timed pause): a silent beat at the hemistich end or break counts as a metrical quantity.
  Use: a metrical model must allow variable ضرب and mid-line units. Score fit with tolerance, not exact match.
- **Nabati scansion differences.**
  - Tanwin is added for the meter and later becomes poetic language (S1:2579).
  - Two adjacent sukuns are allowed, and the second is voweled in recitation, counted as a mutaharrik (S1:2586):
    > «الساكنان يلتقيان في مفردات الشعر الشعبي، ولا يلتقيان في الشعر الفصيح في داخل البيت الشعري»
  - **Khazm:** a voweled letter, often و, links the two hemistichs (S1:2594):
    > «الشعر الشعبي شعر مسموع وأوزانه سماعية»
  - Dialect licences: prolonging vowels (منايه), hā' al-sakt added to هو/انت giving هوه/انته (S1:2629), and the variants ماهوب / هوب / مب / مهب (S1:~2620).
  Use: normalise these variants before scansion, or add them to the lexicon as known forms.
- **Tawafuq al-bunya (structural-agreement theory).**
  > «استغلال لزحافات البحور وعيوب القافية، وكل ما يتعلق بالبنية لمصلحة القصيدة» (S1:1575)
  Defined as the positive effect of structural variation on the poem. The book's examples: the rhyme features change with each topic shift; the placement of short syllables changes at axis changes; and a run of hemistichs beginning with و after a given point. This is an interpretive claim by the author, not a fixed rule.
  Use: (a) treat metrical/rhyme irregularities as possibly intentional; (b) test whether feature changes co-occur with topic changes. This is a hypothesis to test, not a label.
- **Unusual poems.** A poem may have no fixed meter pattern, and the reader may need to vowel a letter to repair the line (S1:~1570). Some editors "corrected" such lines and some composers' tunes followed the reading.

### 2.5 Poem forms, genres, exchange forms
- **المشاكاة (complaint poem).** S1 says a poem of reproach or teasing between poets is *not* mishaka, but "humour and reproach" (S1:1047):
  > «لا يعدّ نوعا من المشاكاة في الأدب الشعبي بل نوعاً من قصائد الدعابة والعتاب»
  I2 describes it as a poem of grief over separation, coldness, reproach or anger, occurring "between two" (I2:536, 542). The S2 anthology has separate sections «قصائد المشاكاة» (S2:471) and «قصائد المجاراة» (S2:1208).
  Use: `genre=mushaka` requires a complaint or sorrow theme and an addressee.
- **المجاراة.** The books give only the S2 section heading. **No definition** is stated in these files.
- **الرد / المردودة / poetic replies.** S1 speaks of "poems of replies" (قصائد الردود) and the listener's search for the story behind them (S1:1047), and mentions "المشاكاة والمردة" as easy to interpret because the story is clear (S1:2948). Replies reuse the addressee's rhyme and often meter (S1:2699-2713: Zayed's reply takes the rhymes of the poem he answers). The reply names the addressee (S1:551).
  Use: `is_reply`, `addressee`, `source_poem_id`. Rhyme and meter matching against the source poem is a strong signal.
- **التغرودة.** Both a meter (see above) and a form: one rhyme for the whole poem, "no ناعشة and قارعة system", and a long drawn-out tune ending with four long syllables (S1:2789).
- **المثلوثة / المربوعة.** Tri- and quadri-hemistich forms on الونة (S1:2685, 2699). In the ruba'iyya the last rhyme returns to the first (S1:2713).
- **الونة** is also used as a tune name («بحور الونة والردح وهي بحور قصيرة الأبيات», S1:1236), so the poem is short.
- **Riddles (الألغاز):** S1:1515 mentions riddle types (درسعي، جمل); Al-Majidi p.41 calls the riddle «أحد أهم أغراض الشعر النبطي» (section 4).
- **Absent from the books:** definitions of المعاياة, الزهيري, الحداء, and the exact contrast between مشاكاة and مجاراة. Do not derive rules for these from the texts.

### 2.6 Opening (matla') conventions
- The books give no formal matla' rule. What S1 says: (a) the opening often starts with a greeting (S1:604, 609); (b) it sets the topic axis and the first rhyme (S1:1270); (c) reply poems often open by naming the addressee (S1:551); (d) an initial statement (الخبر الابتدائي) that is not "used up" gives freshness (S1:2966); (e) the tagh-rudah opens with a relative «لي» to raise curiosity (S1:2338).
- Use: `opening_type` (greeting / addressee-name / description / question) as a weak label only.

### 2.7 Devices affecting annotation (تفعيل، بديع، بيان، معاني)
- **التفعيل** (S1:1410-1461): the receiver completes the meaning, and the poem "is not complete without" that participation (S1:1437). Examples are ambiguous images and counted repetition (مرة x3, S1:1461).
- **The rhyme carries devices:** rhyme drives badi', bayan and ma'ani effects (S1:1477-1496), including how rhyme words force indirect imagery (S1:1494) and word-order (taqdim/ta'khir) effects (S1:1496).
- **Jinas (paronomasia) and rhyme sound** (S1:4190): the vowel-carrying rhyme has voiced repetition, and consonant repetition dominates in the other.
- Use: an optional `device` tag set. Rhyme-word annotation should include `rhyme_role` (direct vs figurative).

### 2.8 Nabati vs classical; dialect and spelling
- Nabati is "young", under four centuries old in its present form, without a scholarly critic tradition, and so **does not follow the classical rules** (S1:1500).
  > «القافية في الأدب الشعبي لا تلتزم بمناهج الأدب الفصيح»
- **Rhyme and meter generate vocabulary.**
  > «نستطيع أن نعد القافية والوزن مصانع لإنتاج مفردات مختلفة» (S1:1737)
  Examples: أعيان / عيان / عيون are chosen by meter and rhyme (S1:1737-1752). ربوعنا vs ربعنا (S1:1799). Words are grouped as poetic, non-poetic and common (S1:1784), and a non-poetic word can be "tamed" by placing it in the rhyme (S1:1818).
  Use: the lexicon needs variant sets. A word's form is partly determined by its position (rhyme word vs hashw).
- **Spelling:** the sources show that transcription follows pronunciation (e.g. «غمظّ» for غمّض, S1:1505). No orthographic standard is stated.
- Emirati markers named: nun al-tawkid in the rhyme (مظللنه, S1:2790s), hā' al-ghayba usage in Emirati poets (S1:4256), and "ماهوب/مب" negations (above).

## 4. From Al-Majidi (BK-005)

Source: the OCR of *The Poems of Al-Majidi* (poet Al-Majidi ibn Zahir; edition with chapters on Nabati poetry and an anthology). Page numbers are **pdf pages** (about equal to printed pages). "Quote" means the OCR text was clean; "OCR, paraphrased" means it was noisy. This book describes the older classical-shaped Nabati style; S1 describes Zayed's 20th-century Emirati practice. Where they differ, both are valid and should be kept as separate profiles (see 4.7).

**4.1 Bayt = shatrayn; terminology (p.17).** A bayt has two halves, the first named الصدر / «الشد» ("what ties the meaning") and the second العجز / «القفل» ("what closes the bayt's meaning"). The rhyme is called القافية or «القارعة», plural «قوارع».
> «كل سطر من السطور يسمى " بيتا " يتكون من شطرين: الصدر ويسمى " الشد", والعجز ويسمى " القفل"» (p.17)
Use: store both names in the schema (`sadr/shad`, `ajuz/qafl`) and treat "qari'a" as an accepted synonym for rhyme in text search. Resolves the earlier gap: قارعة is a rhyme name; ناعشة is still undefined.

**4.2 Rhyme placement (p.17).** The rhyme may be at the end of the qafl only, or the poem may rhyme both shad and qafl, with the two "coordinated" for musical harmony.
> «وقد تكون القافية في نهاية القفل, وقد ينظم على قافيتين في نهاية الشد والقفل ينسق بينهما» (p.17)
Use: confirms S1's muzammama vs muhmala split from a second source, but here the qafl-only pattern is not called rare.

**4.3 Definition by prosody (p.17, OCR, paraphrased).** Nabati verse is speech set to a distinct musical measure, with verse-ends sharing one rhyme letter.

**4.4 Same form as classical Arabic (p.25).** The Nabati qasida keeps one wazn, one qafiya, and a bayt of two hemistichs equal in musical measure through the poem.
> «من حيث التزامها وزناً واحداً وقافية واحدة» (p.25)
> «سهل التقطيع والوزن بميزان الشعر التقليدي وتفاعيله الخليلية» (p.25)
Use: for this style, Khalilian scansion applies; the book explains that the Bedouin dialect needs only a small vowel repair (a "sudden" sukun made mobile) to return to the classical rhythm (p.25, OCR, paraphrased).

**4.5 Poem structure (p.25).** The poet often divides the poem into an introduction, a main theme and a closing.
> «بداية تمهيدية, وموضوع رئيسي, وخاتمة تقليدية» (p.25)
Use: a `section` tag (intro / main / closing) for long poems. The editor also notes Al-Majidi's habit of ending poems with a blessing on the Prophet, and treats a missing blessing as a sign of an incomplete poem (pp.261, 263; OCR, paraphrased).

**4.6 Nabati identity, vocabulary and language (pp.17-18, 24-25).**
- Nabati is «شعر عامي اللغة» resting on the same technical bases as classical poetry in form, meters and rhymes (p.17-18, OCR, paraphrased); the name is explained as coming from «نبط الماء» (water welling up) (p.17, OCR, paraphrased).
- Distinguishing features: simplicity, spontaneity, plain expression, and avoidance of vulgar words and heavy imagery (p.24, OCR, paraphrased).
- New words are accepted if they serve the poem and are not vulgar; the Bedouin dialect must remain the base (p.18, OCR, paraphrased).
Use: lexicon items get a register flag (Bedouin core / accepted new / vulgar).

**4.7 Differences from S1.** S1 (Zayed) says hemistichs may be unequal and stresses per-hemistich rhyme (muzammama). Al-Majidi (p.25) presents equal hemistichs, one wazn, one rhyme. Suggested handling: a `style_period` field (classical-shaped vs 20th-century Emirati) so meter checks can be strict for one and tolerant for the other.

**4.8 Genre notes.** Riddles (الألغاز) are described as a major Nabati purpose (p.41). Al-Majidi's main purpose is wisdom, preaching and proverbs, with description, pride, elegy and love as sub-purposes (p.25, OCR, paraphrased). The book credits him with using the **البحر الهلالي** to describe nature (p.26, OCR, paraphrased).
Use: `purpose` field with values including wisdom, riddle, elegy, love, description.

**4.9 Editorial notes about rhyme and meter (pp.208-334).**
- **ياء الإشباع** (a lengthening ي added to every rhyme word) is present in some manuscripts and absent in others, and the editor keeps the manuscript reading (pp.222, 239, 246; OCR, paraphrased).
- **ألف الإطلاق** is «لزمها» in هائية poems, i.e. the rawi ه is followed by a fixed ا (pp.234, 265, 271, 279).
- Poem 4's rhyme is «نون مكسورة مشبعة بالمد» (p.227).
- A poem is called **مُصرّعة** when each bayt has two hemistichs that rhyme with each other (p.289, OCR, paraphrased: «ذات مصراعين في كل بيت»).
- The editors use meter and rhyme as **authenticity tests**: a line «مكسور الوزن في شطره الأول» or with a different rhyme from the poem is treated as an intrusion or scribal error (pp.293, 295-296; OCR, paraphrased).
Use: `rhyme_extension` (ya' al-ishba', alif al-itlaq, madd), `is_musarra'a`, `manuscript_variant` and `metrical_break_flag` fields.

**4.10 Per-poem labels stated by the editor.** "-" means the editor gives no meter. The letter is the rhyme letter as named in the header (لامية = rawi ل). Verse count is as stated.

| Poem (edition order) | pdf page | Rhyme letter / type | Meter given | Verses |
|---|---|---|---|---|
| 1 | 210 | لامية | التقارب | 72 |
| 2 | 216 | بائية | - | 66 |
| 3 | 222 | ميمية (ya' al-ishba' in one ms.) | - | 57 |
| 4 | 227 | نونية, مكسورة مشبعة بالمد | الوافر | 74 |
| 5 | 234 | هائية, ألف الإطلاق | الكامل | 51 |
| 6 | 239 | لامية (ya' al-ishba' variants) | - | 69 |
| 7 | 246 | عينية (ya' al-ishba' variants) | - | 68 |
| 8 | 253 | ميمية (ordinal garbled in OCR) | - | 40 |
| 9 | 257 | هائية | - | 38 |
| 10 | 261 | لامية (incomplete) | - | 20 |
| 11 | 263 | دالية (incomplete) | - | 22 |
| 12 | 265 | هائية, ألف الإطلاق | - | 59 |
| 13 | 271 | هائية, ألف الإطلاق | - | 44 |
| 14 | 275 | لامية | الطويل | 44 |
| "Bint Ibn Zahir" (القصيدة اليتيمة) | 279 | هائية, ألف الإطلاق | - | 31 |
| Extra set, 1 | 310 | دالية | - | 31 |
| Extra set, 2 | 313 | بائية | - | 50 |
| Extra set, 3 | 317 | not legible in OCR | - | 49 |
| Extra set, 4 | 321 | سينية | - | 43 |
| Extra set, 5 | 325 | نونية (two partial mss.: 21 and 14 verses) | - | 21 |

In the Illuminations chapter (pp.174-206) the editor also states: a نونية of 74 verses «من البحر الوافر» (p.175), a لامية of 72 verses (p.188), a بائية of 66 verses (p.192), a هائية (p.200) and a 24-verse poem (p.200). These match poems 4, 1 and 2 (the others are not tied to a number in the OCR).

**OCR caveats.** The OCR text has stray marks, dropped letters and merged words (for example «الوروثء», «اللوسيقي», ياء/تاء confusions). Verse text pages (e.g. p.190) are unreliable for rhyme extraction; use the printed editor headers only. Poem 8's ordinal and poem "Extra 3"'s rhyme letter could not be read. Only pages 11-66, 174-206 and 208-334 were OCRed; the contents pages (maj2) were not used.

## 5. Suggested annotation fields for DS03 / DS04

| Field | Values | Source rule |
|---|---|---|
| `n_hemistichs` | 2 / 3 / 4 | 2.1 (muthallatha, murabba'a) |
| `hemistich_names` | sadr=shad / ajuz=qafl | 4.1 |
| `rhyme_scheme_type` | muzammama / muhmala (qafl-only) / musarra'a | 2.1, 4.2, 4.9 |
| `sadr_rawi`, `ajuz_rawi` | letter (phonetic) | 2.2 |
| `rawi_change_flag` | bool | 2.2 |
| `rawi_state` (per hemistich) | muqayyad / mutlaq | 2.3 |
| `radf` (per hemistich) | و / ا / ي / none | 2.3 |
| `pre_rawi_vowel` (per hemistich) | a / i / u / none | 2.3 (sinad) |
| `rhyme_extension` | ya' al-ishba' / alif al-itlaq / madd / none | 4.9 |
| `rhyme_equivalence` | ض/ظ, س/ص, ن/م applied | 2.2 |
| `rhyme_mutamakkina` | yes / no / unsure | 2.3 |
| `bahr_nabati` | ردح / ونة / سجع / سامر / صخري / تغرودة / مسحوب / هلالي / other | 2.4 |
| `bahr_classical_analogue` | سريع / مجتث / وافر / طويل / none | 2.4 |
| `bahr_editor_label` | التقارب / الوافر / الكامل / الطويل / none (label given by the editor) | 4.10 |
| `rhyme_letter_editor_label` | e.g. لامية | 4.10 |
| `verse_count_stated` | int (compare to counted verses) | 4.10 |
| `hemistich_length_diff` | int | 2.1, 2.4, 4.7 |
| `khazm_present`, `sakt_ha`, `two_sukun` | bool | 2.4 |
| `tawafuq_shift` | bool per line | 2.4 (hypothesis) |
| `genre` | mushaka / mujara / reply / tagh-rudah / humour-reproach / riddle / other | 2.5, 4.8 |
| `purpose` | wisdom / elegy / love / description / riddle / pride | 4.8 |
| `is_reply`, `addressee`, `source_poem_id` | | 2.5 |
| `opening_type` | greeting / addressee / description / other | 2.6 |
| `section` | intro / main / closing | 4.5 |
| `closing_blessing` | bool | 4.5 |
| `style_period` | classical-shaped / 20th-century Emirati | 4.7 |
| `manuscript_variant`, `metrical_break_flag` | bool | 4.9 |
| `lexeme_variant_set`, `word_class` | poetic / non-poetic / shared | 2.8 |
| `register` | Bedouin core / accepted new / vulgar | 4.6 |

## Gaps
No definition in any source for: مجاراة, which of ناعشة is sadr or ajuz (قارعة is a synonym for rhyme in Al-Majidi p.17, not a half-verse name), formal matla' rules, or a spelling standard. The Bin Tannaf and Bin Mitrif dumps hold verse only. Most Al-Majidi poems carry no meter label. Al-Majidi OCR is noisy, so quotes are limited to p.17, 25, 227, 234 and 289 fragments.
