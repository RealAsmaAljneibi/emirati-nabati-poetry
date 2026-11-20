"""
letters.py - the spelling and mark metrics for readings. Letters are compared with spaces ignored; the cost of each letter difference and of each mark
difference comes from what the owner's own readings do (results/reading_patterns.md, results/vowel_licences.md; rulings 8, 10, 11, 12 of 10 Nov 2026).
The rule behind every cost: a spelling that keeps the Khalili string is free; a change that adds, removes or moves a metrical symbol is an error.
The licensed edge long-vowel letters are learnt from printed text -> reading pairs of the development pool. No verse is stored here.
"""
import collections
import unicodedata
import lib

VOWELS = set("اويى")
SUN = set("تثدذرزسشصضطظلن")
EDGE = ("start", "end")


def chars(text):
    """letters of a reading as [(letter, position in its word, mark class)], position in start / mid / end / single,
    mark class S (sukun) / V (a vowel mark or tanwin) / N (none); spaces and tatweel dropped"""
    out = []
    for w in lib.norm(text).split():
        ls, marks = [], []
        for c in w:
            if lib.is_letter(c) and c != "ـ":
                ls.append(c); marks.append("")
            elif ls and unicodedata.category(c) == "Mn":
                marks[-1] += c
        for i, c in enumerate(ls):
            pos = "single" if len(ls) == 1 else "start" if i == 0 else "end" if i == len(ls) - 1 else "mid"
            m = marks[i]
            out.append((c, pos, "S" if "ْ" in m else "V" if any(x in m for x in "ًٌٍَُِ") else "N"))
    return out


def _align(a, b):
    """edit-distance alignment of two letter lists -> ops (kind, a_item or None, b_item or None)"""
    n, m = len(a), len(b)
    D = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1): D[i][0] = i
    for j in range(m + 1): D[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i][j] = min(D[i - 1][j] + 1, D[i][j - 1] + 1, D[i - 1][j - 1] + (a[i - 1][0] != b[j - 1][0]))
    i, j, ops = n, m, []
    while i or j:
        if i and j and D[i][j] == D[i - 1][j - 1] + (a[i - 1][0] != b[j - 1][0]):
            ops.append(("ok" if a[i - 1][0] == b[j - 1][0] else "sub", a[i - 1], b[j - 1])); i -= 1; j -= 1
        elif i and D[i][j] == D[i - 1][j] + 1:
            ops.append(("del", a[i - 1], None)); i -= 1
        else:
            ops.append(("ins", None, b[j - 1])); j -= 1
    return ops[::-1]


# mark costs (10 Nov 2026, owner: "do not penalise the type of mark if the real letter has a mark ... more penalty if it is sukun but the model does not give it sukun").
# Which vowel it is costs nothing; a missed sukun costs 1; an extra sukun on a moving letter 0.5; a vowel mark replaced by none (or none by a vowel mark) 0.5.
# Long-vowel letters count like any letter: her readings mark them (2005 sukun, 838 vowel mark, 39 none). The last letter is not cheaper: its sukun/vowel
# variation across repeated words (4.5 %) is a per-line metrical choice, not noise (30 of 33 cases are before an ordinary word, not an article).
MARK_COST = {("S", "V"): 1.0, ("S", "N"): 1.0, ("V", "S"): 0.5, ("N", "S"): 0.5, ("V", "N"): 0.5, ("N", "V"): 0.5}


def mark_errors(gold, pred):
    """aligned letters of two readings -> (summed mark cost, aligned letters, gold sukuns, sukuns the prediction also has, extra sukuns)"""
    cost = n = gs = hit = extra = 0
    for kind, x, y in _align(chars(gold), chars(pred)):
        if kind != "ok":
            continue
        n += 1
        a, b = x[2], y[2]
        gs += a == "S"; hit += a == "S" and b == "S"; extra += a != "S" and b == "S"
        cost += MARK_COST.get((a, b), 0.0)
    return cost, n, gs, hit, extra


def learn(pairs, min_count=10):
    """pairs of (printed text, owner's reading) -> ({(letter, position, dropped/added): count}, licensed set of (letter, position)).
    Counts the vowel letters at word start / end that the owner's reading adds or drops relative to the print; a pair is licensed when both directions
    together reach min_count."""
    cnt = collections.Counter()
    for printed, reading in pairs:
        for kind, x, y in _align(chars(printed), chars(reading)):
            if kind == "del" and x[0] in VOWELS and x[1] in EDGE: cnt[(x[0], x[1], "dropped")] += 1
            if kind == "ins" and y[0] in VOWELS and y[1] in EDGE: cnt[(y[0], y[1], "added")] += 1
    tot = collections.Counter()
    for (l, p, _), n in cnt.items(): tot[(l, p)] += n
    return cnt, {k for k, v in tot.items() if v >= min_count}


def _costs(text, licensed):
    """cost of inserting or deleting each letter of a reading (results/reading_patterns.md; rulings 11 and 12).
    0   an edge long-vowel letter the owner often adds or drops (her ruling of 10 Nov); a doubled letter (a shadda written out: 178 of 258 added doubles have a
        shadda in the print); the article's alif after a prefix (not pronounced); the article lam before a sun letter (she writes it as a lam, as the doubled
        sun letter, or not at all; the first two are one sound, so the spelling is free)
    1   the article lam before a moon letter (always sakin in her readings, so dropping it removes a symbol; moving it onto the previous word costs nothing
        because spaces are ignored); a last-letter nun written for tanwin (a sakin symbol the print leaves out); everything else.
    What this metric cannot see: a doubled letter reduced to one letter without a shadda (a missed gemination); the metrical edit distance catches it."""
    out = []
    for w in lib.norm(text).split():
        ls = [c for c in w if lib.is_letter(c) and c != "ـ"]
        for i, c in enumerate(ls):
            pos = "single" if len(ls) == 1 else "start" if i == 0 else "end" if i == len(ls) - 1 else "mid"
            if c in VOWELS and pos in EDGE and (c, pos) in licensed: out.append(0.0)
            elif (i and ls[i - 1] == c) or (i + 1 < len(ls) and ls[i + 1] == c): out.append(0.0)
            elif c == "ل" and i == 1 and ls[0] == "ا" and i + 1 < len(ls) and ls[i + 1] in SUN: out.append(0.0)
            elif c == "ا" and pos == "mid" and ls[i + 1] == "ل" and ls[i - 1] != "ا": out.append(0.0)
            else: out.append(1.0)
    return out


def distance(gold, pred, licensed):
    """weighted letter edit distance gold vs predicted reading; inserting or deleting a letter costs its pattern cost (see _costs), a substitution costs 1.
    -> (distance, length of the gold letters)"""
    a, b = chars(gold), chars(pred)
    ca, cb = _costs(gold, licensed), _costs(pred, licensed)
    n, m = len(a), len(b)
    prev = [0.0] * (m + 1)
    for j in range(1, m + 1): prev[j] = prev[j - 1] + cb[j - 1]
    for i in range(1, n + 1):
        cur = [prev[0] + ca[i - 1]]
        for j in range(1, m + 1):
            cur.append(min(prev[j] + ca[i - 1], cur[-1] + cb[j - 1], prev[j - 1] + (a[i - 1][0] != b[j - 1][0])))
        prev = cur
    return prev[-1], n
