"""
segment.py - O1 rule segmenter: raw poem text -> hemistich and verse-line (bayt) boundaries, in the DS12 format
({"offset": n, "type": "hemistich" | "bayt"}, offset = exclusive end in the raw text). Deterministic, no model, no LLM.
Cues, in order (`kind` = the document's source type, "book" or "transcript", which the corpus records; with kind "book" a line without a wide gap is a whole
single-hemistich bayt):
  1. a line break ends a text line; blank lines are ignored;
  2. inside a line, a run of 3 or more spaces separates the first from the second hemistich (the layout of the extracted books);
  3. a line with no such run is one hemistich of a two-hemistich bayt when the document is mostly made of such lines
     (transcripts: first hemistich on one line, second on the next -> lines are paired), or two hemistichs on one line when the document's
     lines are long (about twice the usual length): then the line is cut after its first floor(n/2) words;
     otherwise the line is a whole single-hemistich bayt (mashtour).
Nothing here reads a rhyme or a meter, so it cannot be fooled by a poem that breaks the rhyme.
"""
import re
import statistics

WIDE = re.compile(r" {3,}")


def _lines(raw):
    out, pos = [], 0
    for ln in raw.split("\n"):
        stripped = ln.strip()
        if stripped:
            start = pos + (len(ln) - len(ln.lstrip()))
            out.append((start, start + len(stripped), stripped))
        pos += len(ln) + 1
    return out


def _word_cut(text):
    """index (in text) of the space after the first floor(n/2) words, n = words in the line; None for a one-word line.
    In the hand-typed transcripts the first hemistich is the shorter one (4|5, 5|5, 6|7 words); a letter or rhyme cue was tried on the
    development documents and was not better than this count."""
    ms = list(re.finditer(r"\S+", text))
    if len(ms) < 2:
        return None
    return ms[len(ms) // 2 - 1].end()


def segment(raw, kind=None):
    lines = _lines(raw)
    if not lines:
        return []
    wide = [bool(WIDE.search(t)) for _, _, t in lines]
    plain = [i for i, w in enumerate(wide) if not w]
    mode = "wide" if (sum(wide) >= len(lines) / 2 or kind == "book") else None
    if mode is None:
        words = [len(t.split()) for _, _, t in lines]
        # a document of mostly long lines carries two hemistichs per line; of short lines, one per line
        mode = "double" if statistics.median(words) >= 7 else "paired"
    cuts = [_word_cut(t) for _, _, t in lines]
    out, pend = [], None            # pend = end offset of an unpaired first hemistich (paired mode)
    for (s, e, t), w, cut in zip(lines, wide, cuts):
        if w:
            m = WIDE.search(t)
            out += [{"offset": s + m.start(), "type": "hemistich"}, {"offset": e, "type": "hemistich"}, {"offset": e, "type": "bayt"}]
        elif mode == "wide":                      # a plain line inside a wide document: a whole single-hemistich bayt
            out.append({"offset": e, "type": "bayt"})
        elif mode == "double":
            if cut is None:
                out.append({"offset": e, "type": "bayt"})
            else:
                out += [{"offset": s + cut, "type": "hemistich"}, {"offset": e, "type": "hemistich"}, {"offset": e, "type": "bayt"}]
        else:                                     # paired
            if pend is None:
                out.append({"offset": e, "type": "hemistich"}); pend = e
            else:
                out += [{"offset": e, "type": "hemistich"}, {"offset": e, "type": "bayt"}]; pend = None
    if pend is not None:                          # an odd last line: it was a whole bayt
        out = [b for b in out if b["offset"] != pend] + [{"offset": pend, "type": "bayt"}]
    return sorted(out, key=lambda b: (b["offset"], b["type"] != "hemistich"))
