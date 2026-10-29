"""
footnotes.py - footnotes of the books -> sheets `footnotes` and `glossary` of DS01_poems.xlsx.

  * Zayed (docx): real Word footnotes. Most are sources, variant readings or attributions, not term
    definitions; each is classified (kind) and linked to its poem and bayt.
  * Bin Mitrif (PDF): the notes at the foot of the page are the glossary: «term: meaning». Each is split
    into terms and linked to the bayt that carries its marker.
Nothing is invented: the text is copied from the book; the split into term / meaning is flagged for
the expert (Bu Nasser) to confirm.
"""
import re

import fix_text

_CIT = re.compile(r"^(جريد|ديوان|مجلة|ص\s*\d|شريط|أغنية|مقابلة|موقع|كتاب|لقاء|برنامج|المصدر|لآلىء|تراثنا|أعذب|حساب|غرايس|قصاصة)")


def classify(text):
    if re.search(r"بدلا من|بدلاً من", text):
        return "variant"
    if "قصيدة مجاراة" in text:
        return "related_poem"
    if re.search(r"\sأي\s|المقصود", text):
        return "definition?"
    if re.search(r"نسبت|مصدر القصيدة|أورد|تعاون|رواية|يخاطب|غنى|الرد لم يرد", text):
        return "attribution"
    if _CIT.search(text) or re.search(r"ص\s*\d|بتاريخ|ج\d", text):
        return "citation"
    return "other"


def split_terms(text):
    """'a: x. -b: y. c: z.' -> [(a, x), (b, y), (c, z)]; no colon -> [('', text)]"""
    pieces = [p.strip(" -") for p in re.split(r"\.\s*-?\s*|\s+-\s+", text) if p.strip(" -")]
    out = []
    for p in pieces:
        if ":" in p:
            t, d = p.split(":", 1)
            out.append([t.strip(" -"), d.strip()])
        elif out:
            out[-1][1] += ". " + p
        else:
            out.append(["", p])
    return [tuple(x) for x in out] or [("", text)]


def term_in(term, hemistichs):
    """does the term occur in the bayt as whole words? Diacritics are ignored and a bayt word may carry a
    prefix/suffix (و ب ال ... ه ها), but a 1-2 letter term must match a whole word."""
    tt = [fix_text.base(t) for t in term.split() if fix_text.base(t)]
    if not tt:
        return False
    words = [fix_text.base(w) for h in hemistichs for w in h.split() if fix_text.base(w)]
    for i in range(len(words) - len(tt) + 1):
        if all((w == t) if len(t) <= 2 else (t in w and len(w) <= len(t) + 3)
               for w, t in zip(words[i:i + len(tt)], tt)):
            return True
    return False


def classify_majidi(text):
    """Al-Majidi's notes are a critical apparatus: manuscripts / other collections and variant readings"""
    if re.search(r"مخطوط|نقلا|نقلاً|ص\s*\d", text):
        return "source"
    if re.search(r"وردت|ورد|فقط|عند", text):
        return "variant_or_source"
    return "other"


_AY = re.compile(r"(?:^|\s)((?:ال)?[\u0621-\u064A\u064B-\u0652]{2,})\s+(?:أي|يعني|بمعنى)\s+([^.،؛]+)")


def ay_terms(text):
    """'... الغطو أي اللغز الذي ...' -> [('الغطو', 'اللغز الذي ...')]: a dialect word glossed in a commentary
    footnote (Zayed volumes). Citations are skipped."""
    if classify(text) == "citation":
        return []
    return [(t, " ".join(m.split())) for t, m in _AY.findall(text) if t not in _NOT_TERMS]


# function words before أي ('في أي مصدر', 'على أي حال', 'لم يكن أي'): أي means 'any' there, not 'that is'
_NOT_TERMS = {"هو", "هي", "وهو", "وهي", "في", "على", "من", "إلى", "الى", "عن", "يكن", "تكن", "لم", "أو", "او",
              "لا", "ما", "بلا", "دون", "بدون", "ولا", "وفي", "وعلى", "ومن", "كان", "كانت", "هناك", "لديه"}
