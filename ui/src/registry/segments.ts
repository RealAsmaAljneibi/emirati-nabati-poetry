import type { Segment } from "./types";

// TODO(owner): confirm that s6 belongs behind the curation gate.
// s1 lists b3 because the owner added s1 to the audience of fragment-search (spec §4.2 listed b1 b2 b4 b7 (b8)).
export const SEGMENTS: Segment[] = [
  { id: "s1", nameAr: "الشعراء والهواة", nameEn: "Poet & Practitioner", gate: "poet", bucketIds: ["b1", "b2", "b3", "b4", "b7", "b8"], icon: "feather" },
  { id: "s2", nameAr: "المتلقي والملحن", nameEn: "General Audience & Composers", gate: "enthusiast", bucketIds: ["b3", "b4", "b5"], icon: "headphones" },
  { id: "s3", nameAr: "المعلمون والتربويون", nameEn: "Educators & Schools", gate: "enthusiast", bucketIds: ["b6", "b3", "b1", "b5", "b8"], icon: "school" },
  { id: "s4", nameAr: "الناشئة والطلاب", nameEn: "Youth & Students", gate: "enthusiast", bucketIds: ["b6", "b1", "b4", "b3"], icon: "sparkles" },
  { id: "s5", nameAr: "موثقو التراث والمساهمون", nameEn: "Heritage Documenters", gate: "curation", bucketIds: ["b2", "b1", "b8", "b7", "b5"], icon: "archive" },
  { id: "s6", nameAr: "لجان التحكيم والمسابقات", nameEn: "Judging Committees", gate: "curation", bucketIds: ["b9", "b7", "b1"], icon: "scale" },
];
