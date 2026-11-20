"""
poem_metrics.py - two poem-level metrics added 12 Nov 2026 (owner's request: a more tolerant metrical distance that looks at the poem's
corresponding hemistichs, and a rhyme metric built on the short and long vowels of the line end).

1. Class metrical distance and the tolerant metrical distance.
   The engine compares every first hemistich with the poem's other first hemistichs and every second with the other seconds (the class
   reference, METHODOLOGY S5). `class_distance` is the normalised edit distance between the Khalili string of a predicted reading and the
   nearest string its class accepts (the owner's anchors may list several). `tolerant_med` is the smaller of the distance to the gold
   reading's string and the class distance: a predicted reading that sounds either like the owner's reading or like the poem's meter for
   that class costs nothing. When the gold line is sound the two distances coincide (except for classes that accept several strings);
   when the gold line is broken, a prediction that fits the poem's meter is no longer charged for not reproducing the break.

2. Rhyme sound. The rhyme is phonetic (qafiya.py): the tail of the last word from the last still letter back to the previous still letter,
   with the moving letter before it. `sound_tail` writes that tail as letters WITH their short vowels (a / u / i, tanwin as an / un / in,
   0 for a still letter; long vowels are letters and so are still). `letters_tail` keeps the letters only (consonants and long vowels), which
   is what the engine's rhyme key sees. A predicted reading preserves the rhyme sound when its sound tail equals the gold's.
No verse is stored here; the functions take readings as arguments.
"""
import re, unicodedata
import metrics
from emirati_poetry.wazn import khalili, notation, qafiya as qf

VOWEL = {"َ": "a", "ُ": "u", "ِ": "i", "ً": "an", "ٌ": "un", "ٍ": "in"}


def beats(khalili_string):
    """the hearing writing of a Khalili string (notation.py, BN-N p.11): ب short beat, – long beat, 0 a lone still letter"""
    return notation.syllables(khalili_string or "")


def beat_distance(pred_metrical, gold_metrical):
    """normalised edit distance over the beats (short / long / lone) instead of the symbols: the metrical distance as the ear counts it. None when a string is missing."""
    if pred_metrical is None or gold_metrical is None:
        return None
    a, b = beats(pred_metrical), beats(gold_metrical)
    m = max(len(a), len(b))
    return metrics.edit_distance(a, b) / m if m else 0.0


def beat_recall(pred_metrical, gold_metrical):
    """the metric for ب and – (owner, 12 Nov 2026): align the two beat sequences by edit distance and count, for the long beats and for the short
    beats of the gold, how many the prediction keeps as the same beat. -> {"long_gold", "long_hit", "short_gold", "short_hit"}; None without strings."""
    if pred_metrical is None or gold_metrical is None:
        return None
    a, b = beats(gold_metrical), beats(pred_metrical)
    n, m = len(a), len(b)
    D = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1): D[i][0] = i
    for j in range(m + 1): D[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i][j] = min(D[i - 1][j] + 1, D[i][j - 1] + 1, D[i - 1][j - 1] + (a[i - 1] != b[j - 1]))
    i, j, hit = n, m, {notation.LONG: 0, notation.SHORT: 0}
    while i and j:
        if D[i][j] == D[i - 1][j - 1] + (a[i - 1] != b[j - 1]):
            if a[i - 1] == b[j - 1] and a[i - 1] in hit:
                hit[a[i - 1]] += 1
            i -= 1; j -= 1
        elif D[i][j] == D[i - 1][j] + 1:
            i -= 1
        else:
            j -= 1
    return {"long_gold": a.count(notation.LONG), "long_hit": hit[notation.LONG], "short_gold": a.count(notation.SHORT), "short_hit": hit[notation.SHORT]}


def show_tail(tail):
    """'تaب0' -> 'ت·a ب·0' for display"""
    return " ".join(f"{l}·{c}" for l, c in re.findall(r"([ء-ي])([a-z0-9?]+)", tail))


def class_distance(pred_metrical, allowed):
    """normalised edit distance from the predicted Khalili string to the nearest string the class accepts; None without a string or a reference"""
    if not pred_metrical or not allowed:
        return None
    return min(metrics.normalised_edit_distance(pred_metrical, a) for a in allowed)


def tolerant_med(pred_metrical, gold_metrical, allowed):
    """min(distance to the gold string, distance to the class); None when neither exists"""
    ds = [d for d in (metrics.metrical_edit_distance(pred_metrical, gold_metrical), class_distance(pred_metrical, allowed)) if d is not None]
    return min(ds) if ds else None


def _tail_symbols(symbols):
    """the rhyme tail of the last word, as qafiya.features defines it -> list of symbols (possibly empty)"""
    if not symbols:
        return []
    word = [s for s in symbols if s["word"] == symbols[-1]["word"]]
    e = len(word) - 1
    while e >= 0 and word[e]["state"] != "0":
        e -= 1
    if e < 0:
        return []
    p = e - 1
    while p >= 0 and word[p]["state"] != "0":
        p -= 1
    start = max(0, p - 1) if p >= 0 else 0
    return word[start:e + 1]


def _mark(reading, idx):
    """the short vowel written after the letter at `idx` (combining marks only) -> a / u / i / an / un / in / '' """
    j = idx + 1
    out = ""
    while j < len(reading) and unicodedata.category(reading[j]) == "Mn":
        out = VOWEL.get(reading[j], out)
        j += 1
    return out


def sound_tail(reading, original=None):
    """rhyme tail with its vowels, e.g. letter+vowel pairs joined: still letters get 0; '' when the reading has no still letter at the end"""
    r = khalili.scan_symbols(reading, original)
    if r is None:
        return ""
    reading = unicodedata.normalize("NFC", reading)            # the symbol indices refer to the NFC text (letter_states.py)
    return "".join(qf._norm(s["letter"]) + ("0" if s["state"] == "0" else _mark(reading, s["idx"]) or "?") for s in _tail_symbols(r["symbols"]))


def letters_tail(reading, original=None):
    """the same tail, letters only (consonants and long vowels): the engine's view of the rhyme"""
    r = khalili.scan_symbols(reading, original)
    if r is None:
        return ""
    return "".join(qf._norm(s["letter"]) for s in _tail_symbols(r["symbols"]))
