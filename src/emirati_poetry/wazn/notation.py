"""
notation.py - the two prosodic writings of a line, both always divided into feet.

Identity: the Khalili string of `/` (moving letter) and `0` (still letter). Display: the syllable notation of the expert's notes
(BN-N p.11, second way; Bu Nasser, 6 Nov 2026). Neither replaces the other; the `/0` string stays the identity of a line and of a
foot (taf'ilah).
  ب   one moving letter on its own                          (short syllable)
  –   a moving letter followed by a still one, i.e. `/0`    (long syllable)
  0   a still letter left alone, the second of two (`/00` is written `– 0`): allowed only at the end of a word or of the
      hemistich (R2). A hemistich that ends this way points to a foot that ends in -an or -at: mustafilan مستفعلان,
      fa'ilan فاعلان, fa'ilatan فاعلاتان, mafa'ilan مفاعيلان, fa'ulat فعولات, fa'lan فعلان.
The separator ` | ` stands between feet in BOTH writings; Bu Nasser calls it essential to prosodic writing (9 Nov 2026).
A string with two or more feet and no separator is incomplete: `complete()` says so, the engine counts it (`division_check`).
Strings of these symbols are not verse.
"""
SHORT, LONG, LONE, SEP = "ب", "–", "0", " | "
_LONG_ALIASES = {"–", "—", "-", "ـ"}


def syllables(khalili):
    """'/0//0/0' -> ['–', 'ب', '–', '–']; '/00' -> ['–', '0']"""
    out, i, k = [], 0, khalili or ""
    while i < len(k):
        if k[i] == "/" and i + 1 < len(k) and k[i + 1] == "0":
            out.append(LONG); i += 2
        elif k[i] == "/":
            out.append(SHORT); i += 1
        else:
            out.append(LONE); i += 1
    return out


def syllabic(khalili, spans=None):
    """the ب – 0 writing. `spans` = the feet's symbol spans [[first, last], ...] on the same string -> feet joined by ' | '."""
    if not khalili:
        return ""
    if not spans:
        return " ".join(syllables(khalili))
    return SEP.join(" ".join(syllables(khalili[a:b + 1])) for a, b in spans)


def divided(khalili, spans=None):
    """the `/0` writing with the same separators: '/0/0//0 | /0//0'. Without spans the plain string."""
    if not khalili:
        return ""
    if not spans:
        return khalili
    return SEP.join(khalili[a:b + 1] for a, b in spans)


def complete(text, n_feet):
    """True when a divided string carries one separator between every two feet (n_feet - 1 of them)."""
    if not text:
        return n_feet == 0
    return text.count(SEP.strip()) == max(n_feet - 1, 0)


def to_khalili(text):
    """the reverse: 'ب – – – | ب – ب –' -> '//0/0/0//0//0'. Separators and spaces are ignored; o/O count as the lone still letter."""
    out = []
    for ch in text or "":
        if ch == SHORT:
            out.append("/")
        elif ch in _LONG_ALIASES:
            out.append("/0")
        elif ch in "0oO٠":
            out.append("0")
        elif ch in " |\t":
            continue
        elif ch == "/":
            out.append("/")
        else:
            raise ValueError(f"not a syllable symbol: {ch!r}")
    return "".join(out)
