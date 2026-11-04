"""
scan.py - a reading (the hemistich in Emirati phonetic writing) -> / and 0 -> 2s and 3s -> taf'ilat -> meter.

Starts from the reference scanner of the Expert Rules (docs/knowledge/NABATI_METERS_GUIDELINE.md, section 4.3) and keeps
its behaviour, including this one (owner ruling 1, 30 Oct 2026): a letter with no mark is not pronounced and is dropped.
Madd letters ا و ي ى after a short vowel are still madd. Every dropped letter is recorded in `dropped_letters`.
Differences from the reference, all additions: the dropped letters and their reason, the character span of every
sound in the reading, issue flags where the reference stays silent, and the taf'ila divider rules for ANY sequence
(sections 3.1-3.2), not only the sequences of the lookup table.

A reading is a draft; nothing here decides which reading is right. Laḥn (melody) is not judged.
Char indices refer to the reading after NFC normalisation, the same text pipeline/ds03_states.py indexes.
"""
import re
import unicodedata
from collections import Counter

from meters2s3s import BY_CODE, BY_FLAT, GROUP1, GROUP2, TAFILAT

HIDDEN_ALIF_MAP = {
    "هَذَا": "هَاذَا", "هَذِي": "هَاذِي", "هَذِهِ": "هَاذِهِ", "ذَلِكَ": "ذَالِكَ", "لَكِنْ": "لَاكِنْ",
    "لَكِنَّ": "لَاكِنَّ", "اللَّه": "اللَّاه", "الرَّحْمَن": "الرَّحْمَان",
}
FATHA, DAMMA, KASRA = "َ", "ُ", "ِ"
SHORT_VOWELS = {FATHA, DAMMA, KASRA}
TANWIN_MAP = {"ً": FATHA + "نْ", "ٌ": DAMMA + "نْ", "ٍ": KASRA + "نْ"}
SUKUN, SHADDA, MADDA = "ْ", "ّ", "آ"
MADD_LETTERS = {"ا", "و", "ي", "ى"}
IGNORED = {"ـ"} | set("\"“”„‟«»‹›'‘’")   # tatweel, quotation marks
ALIF, LAM, WAW = "ا", "ل", "و"


def _replace_tracked(chars, old, new):
    """str.replace on a list of (char, source_index); inserted characters take the index of the first replaced one."""
    text, out, i = "".join(c for c, _ in chars), [], 0
    while i < len(chars):
        if text.startswith(old, i):
            idx = chars[i][1]
            out += [(c, idx) for c in new]
            i += len(old)
        else:
            out.append(chars[i])
            i += 1
    return out


def _drop(dropped, base, idx, reason):
    dropped.append({"index": idx, "char": base, "reason": reason})


def to_phonetic(reading, final_unmarked="drop"):
    """-> (phonetic [(letter, '/'|'0', index)], dropped [{index, char, reason}], issues).
    final_unmarked: 'drop' (ruling 1) or 'sakin' (keep an unmarked word-final consonant as sākin: the lines the owner
    has flagged for re-check, see owner_recheck)."""
    chars = [(c, i) for i, c in enumerate(unicodedata.normalize("NFC", reading or "")) if c not in IGNORED]
    for k, v in HIDDEN_ALIF_MAP.items():
        chars = _replace_tracked(chars, k, v)
    chars = _replace_tracked(chars, MADDA, "أ" + FATHA + ALIF)
    for tanwin, rep in TANWIN_MAP.items():
        chars = _replace_tracked(chars, tanwin, rep)

    tokens = []                                           # [base, diacritics, index]
    for ch, idx in chars:
        if ch == " " or ch.isspace():
            tokens.append([" ", "", idx])
        elif ch in SHORT_VOWELS or ch in (SUKUN, SHADDA):
            if tokens:
                tokens[-1][1] += ch
        else:
            tokens.append([ch, "", idx])

    expanded = []
    for base, diacs, idx in tokens:
        if SHADDA in diacs:
            expanded.append((base, SUKUN, idx))
            expanded.append((base, "".join(d for d in diacs if d != SHADDA), idx))
        else:
            expanded.append((base, diacs, idx))

    phonetic, dropped, issues = [], [], []
    n = len(expanded)
    for i, (base, diacs, idx) in enumerate(expanded):
        if base == " ":
            continue
        word_final = i + 1 == n or expanded[i + 1][0] == " "
        if base == ALIF and not diacs and phonetic and phonetic[-1][:2] == (WAW, "0"):
            if word_final:
                _drop(dropped, base, idx, "silent_alif_after_waw")
                continue
        if base in {ALIF, LAM} and not diacs and phonetic:
            if base == LAM:
                _drop(dropped, base, idx, "unmarked_lam")
                continue
            if i > 0 and expanded[i - 1][0] == " ":
                _drop(dropped, base, idx, "hamzat_wasl")
                continue
        if any(v in diacs for v in SHORT_VOWELS):
            phonetic.append((base, "/", idx))
        elif SUKUN in diacs:
            if (len(phonetic) >= 2 and phonetic[-1][1] == "0" and phonetic[-1][0] in MADD_LETTERS
                    and i >= 2 and expanded[i - 1][0] == " "):
                gone = phonetic.pop()
                _drop(dropped, gone[0], gone[2], "long_vowel_before_sakin")
            phonetic.append((base, "0", idx))
        elif base in MADD_LETTERS and phonetic and phonetic[-1][1] == "/":
            phonetic.append((base, "0", idx))
        elif final_unmarked == "sakin" and word_final and base not in MADD_LETTERS:
            phonetic.append((base, "0", idx))
            issues.append("final_unmarked_kept_as_sakin")
        else:
            _drop(dropped, base, idx, "unmarked")
    return phonetic, dropped, list(dict.fromkeys(issues))


def sounds_of(phonetic, text=""):
    """/0 string -> the 2s and 3s. Adjacent 0s are compressed into one (superheavy syllable, section 4.2 step 3).
    -> (numbers, spans [[start, end)] in the reading, issues)"""
    slices, cur, prev0, issues = [], [], False, []
    for entry in phonetic:
        if entry[1] == "/" and prev0:
            slices.append(cur)
            cur, prev0 = [], False
        cur.append(entry)
        prev0 = entry[1] == "0"
    if cur:
        slices.append(cur)
    numbers, spans = [], []
    for s in slices:
        binary = re.sub(r"0+", "0", "".join(e[1] for e in s))
        if binary == "0":
            issues.append("starts_with_sakin")
            continue
        if not binary.endswith("0"):
            issues.append("ends_with_moving")
            binary += "0"
        if len(binary) > 3:
            issues.append("four_or_more_moving_letters")
        numbers.append(len(binary))
        end = max(e[2] for e in s) + 1
        while end < len(text) and unicodedata.combining(text[end]):          # the last letter's marks belong to the span
            end += 1
        spans.append([min(e[2] for e in s), end])
    return numbers, spans, list(dict.fromkeys(issues))


def split_templates(numbers):
    """The 2s and 3s cut into taf'ila templates by the Group 1 / Group 2 rules (section 3.2), for any sequence.
    Group 1 (starts with 2): every template starts with 2, a divider is never placed before a 3.
    Group 2 (starts with 3): a divider goes before every 3, except that a lone 3 joins the next 3 (مفاعلن, 3-3).
    The one mixed-group meter (المضطرد) is recognised through the meter table, not here.
    -> (templates [[...]], group 1|2|None, issues). Fewest templates wins; a tie is flagged."""
    if not numbers:
        return None, None, []
    if any(x not in (2, 3) for x in numbers):
        return None, None, ["sound_not_2_or_3"]
    group = numbers[0] == 2 and 1 or 2
    allowed = [TAFILAT[t] for t in (GROUP1 if group == 1 else GROUP2)]
    memo = {}

    def best(i):
        if i == len(numbers):
            return [[]]
        if i in memo:
            return memo[i]
        out = []
        for t in allowed:
            if tuple(numbers[i:i + len(t)]) == t:
                out += [[t] + rest for rest in best(i + len(t))]
        memo[i] = out
        return out

    options = best(0)
    if not options:
        return None, group, ["no_template_split"]
    fewest = min(len(o) for o in options)
    options = [o for o in options if len(o) == fewest]
    issues = ["ambiguous_template_split"] if len(options) > 1 else []
    return [list(t) for t in options[0]], group, issues


def meter_of(numbers):
    """Lookup of the whole hemistich in the meter table (13 buhur, derived, majzu, mashtour, innovated); custom if none.
    Also returns the template cut of the matching meter, which settles the mixed-group case."""
    m = BY_FLAT.get(tuple(numbers))
    if m:
        return {"category": m["category"], "name": m["name"], "parent_bahr": m["parent_bahr"]}, [list(t) for t in m["templates"]]
    return {"category": "custom", "name": None, "parent_bahr": None}, None


def divider_string(templates):
    return " / ".join("-".join(map(str, t)) for t in templates)


def scan_reading(reading, final_unmarked="drop"):
    """reading text -> scan dict (see the keys below). No reading, no scan: returns None."""
    if not (reading or "").strip():
        return None
    phonetic, dropped, issues = to_phonetic(reading, final_unmarked)
    numbers, spans, more = sounds_of(phonetic, unicodedata.normalize("NFC", reading))
    issues += more
    matched, templates = meter_of(numbers) if numbers else (None, None)
    group = None
    if templates is None and numbers:
        templates, group, more = split_templates(numbers)
        issues += more
    elif templates:
        group = 1 if templates[0][0] == 2 and all(t[0] == 2 for t in templates) else 2 if all(t[0] == 3 for t in templates) else "mixed"
    binary = "".join(e[1] for e in phonetic)
    return {
        "phonetic": [[ch, state, idx] for ch, state, idx in phonetic],      # the pronounced letters: (letter, / or 0, reading index)
        "khalil_seq": binary,
        "states": binary.replace("/", "1"),
        "dropped_letters": dropped,
        "sounds": numbers,
        "sound_spans": spans,
        "sounds_2_3": divider_string(templates) if templates else "-".join(map(str, numbers)),
        "templates": templates,
        "tafilat": [BY_CODE[tuple(t)] for t in templates] if templates else [],
        "group": group,
        "matched": matched,
        "issues": list(dict.fromkeys(issues)),
    }


# ---------------------------------------------------------------------------------------------- poem level

def blueprint(sound_lists):
    """The most common sequence of 2s and 3s among the given lines (first seen wins a tie); None if there are none."""
    seqs = [tuple(s) for s in sound_lists if s]
    if not seqs:
        return None
    count = Counter(seqs)
    top = max(count.values())
    return list(next(s for s in seqs if count[s] == top))


# ---------------------------------------------------------------------------------------------- licences (رخص)
# Allowances poets use (owner, 3 Nov 2026: accepted with their sources). A licence never changes a reading: it only
# offers another /0 string the line may be heard as. "line" licences may appear in any single line; "poem" licences are
# a choice the poem makes (the ḍarb, applied in pattern.py).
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


def _word_final(phonetic, reading):
    """positions in the /0 string whose letter ends a word of the reading"""
    out = set()
    for k, (_, _, at) in enumerate(phonetic):
        nxt = phonetic[k + 1][2] if k + 1 < len(phonetic) else None
        if nxt is None or " " in reading[at:nxt]:
            out.add(k)
    return out


def licensed_variants(phonetic, reading="", max_uses=2):
    """The ways a line may be heard under the line licences, at most `max_uses` of them at once.
    -> [(sounds tuple, [{"licence", "index"}])], the strict reading first (no licence). Only clean sequences are kept."""
    reading = unicodedata.normalize("NFC", reading or "")
    b = "".join(e[1] for e in phonetic)
    if not b:
        return []
    final = _word_final(phonetic, reading)
    edits = []                                                   # (licence, index, replacement for b[index])
    for k in range(1, len(b) - 1):
        if b[k] == "0" and b[k - 1] == "0":
            edits.append(("two_sukun", k, "/"))
    for k in sorted(final):
        if 0 < k < len(b) - 1 and b[k] == "0" and phonetic[k][0] not in MADD_LETTERS:
            edits.append(("tanwin", k, "/0"))
    if b.startswith("//") and phonetic[0][0] in KHAZM_LETTERS:
        edits.append(("khazm", 0, ""))

    def numbers(x):
        n, _, iss = sounds_of([("", c, i) for i, c in enumerate(x)])
        return tuple(n) if not iss else None
    out, seen = [], set()
    strict = numbers(b)
    if strict:
        out.append((strict, []))
        seen.add(strict)
    for r in range(1, max_uses + 1):
        for combo in __import__("itertools").combinations(edits, r):
            if len({k for _, k, _ in combo}) < r:
                continue
            v = list(b)
            for _, k, new in sorted(combo, key=lambda e: -e[1]):
                v[k] = new
            n = numbers("".join(v))
            if n and n not in seen:
                seen.add(n)
                out.append((n, [{"licence": lic, "index": k} for lic, k, _ in combo]))
    return out


def one_letter_fit(binary, plan):
    """A review hint, never a correction: the first single change to the /0 string that gives exactly the blueprint.
    Tried in order: a sākin letter read moving, a moving letter read sākin, a letter not pronounced, then a moving or
    a sākin letter added. -> {"index": position in the /0 string, "change": ...} or None."""
    if not plan or not binary:
        return None

    def fits(b):
        numbers, _, issues = sounds_of([("", x, k) for k, x in enumerate(b)])
        return not issues and numbers == list(plan)
    for i, x in enumerate(binary):
        for new, change in (("/", "sakin_to_moving"), ("0", "moving_to_sakin"), ("", "not_pronounced")):
            if x != new and fits(binary[:i] + new + binary[i + 1:]):
                return {"index": i, "change": change}
    for i in range(len(binary) + 1):
        for new, change in (("/", "add_moving"), ("0", "add_sakin")):
            if fits(binary[:i] + new + binary[i:]):
                return {"index": i, "change": change}
    return None


def compare(sounds, plan):
    """-> (matches_poem_blueprint, mismatch_at): the index of the first sound that differs from the blueprint."""
    if plan is None or not sounds:
        return None, None
    if list(sounds) == list(plan):
        return True, None
    for k, (a, b) in enumerate(zip(sounds, plan)):
        if a != b:
            return False, k
    return False, min(len(sounds), len(plan))
