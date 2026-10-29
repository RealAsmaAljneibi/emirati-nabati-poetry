"""Matching-view layers L1-L5. Each layer is a pure View -> View function so it can be ablated alone.

None of them touches original_text: a View keeps the origin of every character (see offsetmap).
"""
import unicodedata

from .offsetmap import View, keep, rewrite_chars

ZERO_WIDTH = set(range(0x200B, 0x2010)) | set(range(0x202A, 0x202F)) | set(range(0x2066, 0x206A)) | {0xFEFF}
TATWEEL = "ـ"
# Persian / Urdu / Kurdish lookalikes of Arabic letters (NOT the Gulf گ چ, which belong to L4)
LOOKALIKES = {"ی": "ي", "ې": "ي", "ے": "ي", "ۍ": "ي", "ک": "ك", "ڪ": "ك", "ہ": "ه", "ھ": "ه", "ە": "ه", "ۀ": "ه"}


def _digit(ch):
    d = unicodedata.decimal(ch, None) if unicodedata.category(ch) == "Nd" else None
    return str(d) if d is not None else ch


def _l1_char(ch):
    ch = LOOKALIKES.get(ch, ch)
    ch = unicodedata.normalize("NFKC", ch)  # per character: folds presentation forms U+FB50-FDFF, U+FE70-FEFF
    out = []
    for c in ch:
        if c == TATWEEL or ord(c) in ZERO_WIDTH:
            continue
        c = LOOKALIKES.get(c, c)
        c = _digit(c)
        cat = unicodedata.category(c)
        out.append(" " if cat[0] in "PSZ" or c in "\n\r\t" else c)
    return "".join(out)


def collapse_spaces(view):
    prev_space = True  # also strips leading spaces

    def pred(i, ch):
        nonlocal prev_space
        is_sp = ch == " "
        ok = not (is_sp and prev_space)
        prev_space = is_sp
        return ok

    v = keep(view, pred)
    return keep(v, lambda i, ch: not (ch == " " and i == len(v) - 1))


def l1_unicode(view):
    return collapse_spaces(rewrite_chars(view, _l1_char))


_DIACRITICS = set(range(0x064B, 0x0653)) | {0x0670} | set(range(0x06D6, 0x06EE))


def l2_diacritics(view):
    return keep(view, lambda i, ch: ord(ch) not in _DIACRITICS)


def l3_orthography(view, ya="to_ya", ta_marbuta="to_ha", hamza_seat="fold", collapse_run=3):
    """ya: 'to_ya' (ى→ي) | 'to_maksura' (ي→ى) | 'off'; ta_marbuta: 'to_ha' (ة→ه) | 'to_ta_marbuta' | 'off'."""
    m = {c: "ا" for c in "أإآٱ"}
    if ya == "to_ya":
        m["ى"] = "ي"
    elif ya == "to_maksura":
        m["ي"] = "ى"
    if ta_marbuta == "to_ha":
        m["ة"] = "ه"
    elif ta_marbuta == "to_ta_marbuta":
        m["ه"] = "ة"
    if hamza_seat == "fold":
        m.update({"ؤ": "و", "ئ": "ي"})
    v = rewrite_chars(view, lambda c: m.get(c, c))
    if not collapse_run:
        return v
    # a run of collapse_run or more identical letters becomes one letter
    i = 0
    t = v.text
    drop = set()
    while i < len(t):
        j = i
        while j < len(t) and t[j] == t[i]:
            j += 1
        if j - i >= collapse_run and t[i] != " ":
            drop.update(range(i + 1, j))
        i = j
    return keep(v, lambda i, ch: i not in drop)


def l4_dialect(view, folds):
    """folds = {'letters': {...}, 'words': {...}} taken ONLY from the owner-approved file. Empty = no-op."""
    letters, words = folds.get("letters", {}), folds.get("words", {})
    if not letters and not words:
        return view
    v = rewrite_chars(view, lambda c: letters.get(c, c)) if letters else view
    if not words:
        return v
    out, om, i, t = [], [], 0, v.text
    while i < len(t):
        if t[i] == " ":
            out.append(" ")
            om.append(v.omap[i])
            i += 1
            continue
        j = i
        while j < len(t) and t[j] != " ":
            j += 1
        w = t[i:j]
        new = words.get(w, w)
        n, L = len(new), j - i
        for k, c in enumerate(new):
            out.append(c)
            # monotone map from the new word onto the old one; both ends stay exact
            om.append(v.omap[i + (round(k * (L - 1) / (n - 1)) if n > 1 else 0)])
        i = j
    return View("".join(out), tuple(om))


def l5_compact(view):
    """Layout invariance, character stream: no spaces at all, so reflow and merged abyat cannot hide a copy."""
    return keep(view, lambda i, ch: ch != " ")
