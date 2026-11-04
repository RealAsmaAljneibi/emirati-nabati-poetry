import type { Bucket } from "./types";

// Bucket names are the owner's. The questions are plain Arabic first.
export const BUCKETS: Bucket[] = [
  { id: "b1", nameAr: "ميزان البيت", nameEn: "Rhythm & Rhyme Check", icon: "scale",
    questionAr: "هل تتسق قصيدتي إيقاعًا وقافية؟", questionEn: "Does my poem hold together in rhythm and rhyme?" },
  { id: "b2", nameAr: "الكتابة والنطق", nameEn: "Writing & Pronunciation", icon: "type",
    questionAr: "كيف يُكتب النص وكيف يُنطق؟", questionEn: "How is this written, and how is it said?" },
  { id: "b3", nameAr: "اكتشف القصائد", nameEn: "Discover Poems", icon: "search",
    questionAr: "أين أجد قصيدة، وكيف أفهمها؟", questionEn: "Where do I find a poem, and how do I understand it?" },
  { id: "b4", nameAr: "معجم اللهجة", nameEn: "Dialect Word Bank", icon: "book-open",
    questionAr: "ما معنى هذه الكلمة، وما الكلمة الموثقة المناسبة؟", questionEn: "What does this word mean, and which attested word fits?" },
  { id: "b5", nameAr: "الإلقاء والصوت", nameEn: "Recitation & Voice", icon: "mic",
    questionAr: "كيف تُلقى القصيدة؟", questionEn: "How is the poem performed?" },
  { id: "b6", nameAr: "تعلّم وتدرّب", nameEn: "Learn & Practise", icon: "graduation-cap",
    questionAr: "كيف أتعلم خطوة خطوة؟", questionEn: "How do I learn step by step?" },
  { id: "b7", nameAr: "الأصالة والتشابه", nameEn: "Originality Evidence", icon: "fingerprint",
    questionAr: "هل سبق أن قيل هذا؟", questionEn: "Has this been said before?" },
  { id: "b8", nameAr: "التوثيق والإسناد", nameEn: "Documentation & Attribution", icon: "archive",
    questionAr: "كيف نوثّق القصيدة ونتحقق من قائلها؟", questionEn: "How do we record a poem and confirm who said it?" },
  { id: "b9", nameAr: "مكتب التحكيم", nameEn: "Judging Desk", icon: "gavel",
    questionAr: "كيف نحكّم بإنصاف وبالأدلة؟", questionEn: "How do we judge fairly, with evidence?" },
];
