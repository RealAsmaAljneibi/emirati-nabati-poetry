"""
licences.py - the allowances of METHODOLOGY §11 (owner, 3 Nov 2026: allowed; outside Expert Rules v3.2, Bu Nasser has not
ruled). A licence never changes a reading: it offers another Khalili string the line may be heard as. A line that fits
through one is سليم and records which licence, where, and its source (licences_used). The ḍarb (poem scope) is applied in
consistency.py; the meter السجع is a row of the baḥr library.
"""
import itertools

from . import phonotactics

LICENCES = {
    "two_sukun": {"scope": "line", "source": "book S1:2586; Expert Rules 4.1(6)",
                  "en": "the second of two sukūns is voiced in recitation", "ar": "الساكن الثاني من الساكنين يُحرَّك في الإلقاء"},
    "khazm": {"scope": "line", "source": "book S1:2594",
              "en": "a linking و / ف at the start of the hemistich is outside the meter (khazm)", "ar": "الخزم: حرف ربط (و/ف) في أول الشطر خارج الوزن"},
    "tanwin": {"scope": "line", "source": "book S1:2579; Expert Rules 4.1(3)",
               "en": "tanwin added for the meter on a word-final consonant", "ar": "تنوين يُزاد للوزن على آخر الكلمة"},
    "darb": {"scope": "poem", "source": "book S1:2694",
             "en": "the ḍarb (last foot) may change between lines of the poem", "ar": "الضرب (آخر تفعيلة) قد يتغير بين أبيات القصيدة"},
}
KHAZM_LETTERS = {"و", "ف"}
MADD = {"ا", "و", "ي", "ى"}


def variants(khalili, symbols, max_uses=2):
    """-> [(string, [{"licence", "index"}])], the strict string first (no licence). Only strings with no R1 break are kept."""
    b, n = khalili, len(khalili)
    if not b:
        return []
    edits = []                                                    # (licence, index, replacement)
    for k in range(1, n - 1):
        if b[k] == "0" and b[k - 1] == "0":
            edits.append(("two_sukun", k, "/"))
    for k in range(1, n - 1):
        if b[k] == "0" and symbols[k]["word"] != symbols[k + 1]["word"] and symbols[k]["letter"] not in MADD:
            edits.append(("tanwin", k, "/0"))
    if b.startswith("//") and symbols[0]["letter"] in KHAZM_LETTERS:
        edits.append(("khazm", 0, ""))
    out, seen = [(b, [])], {b}
    for r in range(1, max_uses + 1):
        for combo in itertools.combinations(edits, r):
            if len({k for _, k, _ in combo}) < r:
                continue
            v = list(b)
            for _, k, new in sorted(combo, key=lambda e: -e[1]):
                v[k] = new
            s = "".join(v)
            if s in seen or any(f["rule"] == "R1" for f in phonotactics.check(s)):
                continue
            seen.add(s)
            out.append((s, [{"licence": lic, "index": k, "source": LICENCES[lic]["source"]} for lic, k, _ in combo]))
    return out
