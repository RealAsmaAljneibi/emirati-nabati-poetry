"""A poem (or a pasted query) as hemistichs, with matching views over the whole text (layer L5)."""
import bisect
from dataclasses import dataclass, field

from .. import config as _config
from .matching_view import to_matching_view


@dataclass
class Hemistich:
    hemistich_id: str
    text: str            # original_text, never changed
    position: str = ""   # "sadr" | "ajuz" | ""


@dataclass
class Doc:
    poem_id: str
    hemistichs: list
    meta: dict = field(default_factory=dict)   # poet, group_id, link_type, title, split ...
    text: str = ""
    starts: list = field(default_factory=list)  # offset of each hemistich inside self.text

    def __post_init__(self):
        parts, self.starts, pos = [], [], 0
        for h in self.hemistichs:
            self.starts.append(pos)
            parts.append(h.text)
            pos += len(h.text) + 1  # one "\n" between hemistichs
        self.text = "\n".join(parts)
        self._cache = {}

    @classmethod
    def from_text(cls, poem_id, text, meta=None):
        """A pasted query: each non-empty line is a hemistich; odd lines are read as ʿajuz (rhyme-word masking only)."""
        lines = [ln for ln in text.split("\n") if ln.strip()]
        hs = [Hemistich(f"{poem_id}_{i + 1}", ln, "ajuz" if i % 2 else "sadr") for i, ln in enumerate(lines)]
        return cls(poem_id, hs, meta or {})

    # ---- views -------------------------------------------------------------------------------
    def stream(self, cfg=None, layers=None):
        """One string for the whole poem: line breaks gone, ṣadr/ʿajuz boundaries invisible."""
        key = ("stream", id(cfg), tuple(layers or ()))
        if key not in self._cache:
            self._cache[key] = to_matching_view(self.text, layers, cfg)
        return self._cache[key]

    def compact(self, cfg=None, layers=None):
        cfg = cfg or _config.load()
        names = list(cfg["layers"]["enabled"] if layers is None else layers) + ["L5"]
        key = ("compact", id(cfg), tuple(names))
        if key not in self._cache:
            self._cache[key] = to_matching_view(self.text, names, cfg)
        return self._cache[key]

    def per_hemistich(self, cfg=None, layers=None):
        """[(view, omap)] one per hemistich, omap pointing into self.text."""
        return [to_matching_view(h.text, layers, cfg, base=s) for h, s in zip(self.hemistichs, self.starts)]

    # ---- spans -------------------------------------------------------------------------------
    def spans(self, a, b):
        """Original-text range [a, b) of self.text as spans local to each hemistich it touches."""
        out = []
        i = max(bisect.bisect_right(self.starts, a) - 1, 0)
        while i < len(self.hemistichs) and self.starts[i] < b:
            s, e = self.starts[i], self.starts[i] + len(self.hemistichs[i].text)
            lo, hi = max(a, s), min(b, e)
            if lo < hi:
                out.append({"poem_id": self.poem_id, "hemistich_id": self.hemistichs[i].hemistich_id,
                            "start": lo - s, "end": hi - s})
            i += 1
        return out

    def view_spans(self, omap, a, b):
        return self.spans(omap[a], omap[b - 1] + 1)

    # ---- rhyme words ---------------------------------------------------------------------------
    def rhyme_word_ranges(self, cfg=None):
        """Original ranges (in self.text) of the last word of each ʿajuz: the positions exchange poems share by design."""
        out = []
        for h, s in zip(self.hemistichs, self.starts):
            if h.position != "ajuz":
                continue
            view, om = to_matching_view(h.text, None, cfg, base=s)
            if not view:
                continue
            j = view.rfind(" ") + 1
            out.append((om[j], om[len(view) - 1] + 1))
        return out

    def masked_positions(self, omap, cfg):
        """Indices of a view that fall inside a rhyme word."""
        ranges = self.rhyme_word_ranges(cfg)
        if not ranges:
            return set()
        return {i for i, o in enumerate(omap) if any(a <= o < b for a, b in ranges)}
