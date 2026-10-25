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
    """does the term occur in the bayt (letters only, diacritics ignored)?"""
    t = fix_text.base(term)
    return bool(t) and t in fix_text.base(" ".join(hemistichs).replace(" ", ""))
