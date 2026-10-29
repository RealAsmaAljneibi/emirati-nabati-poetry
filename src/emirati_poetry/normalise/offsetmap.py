"""A text plus, for every character, the index of the original character it came from."""
from dataclasses import dataclass


@dataclass(frozen=True)
class View:
    text: str
    omap: tuple  # omap[i] = index in the original text of view character i

    def __len__(self):
        return len(self.text)

    def original_range(self, a, b):
        """Half-open original range covering view[a:b]. Characters deleted between a and b are included."""
        if not 0 <= a < b <= len(self.text):
            raise ValueError("empty or out-of-range view slice")
        return self.omap[a], self.omap[b - 1] + 1


def identity(text, base=0):
    return View(text, tuple(range(base, base + len(text))))


def rewrite_chars(view, fn):
    """Replace every character c by fn(c) (any length, possibly empty); new characters keep c's origin."""
    out, om = [], []
    for ch, o in zip(view.text, view.omap):
        r = fn(ch)
        out.append(r)
        om.extend([o] * len(r))
    return View("".join(out), tuple(om))


def keep(view, pred):
    """Drop the characters for which pred(index, char) is false."""
    out, om = [], []
    for i, (ch, o) in enumerate(zip(view.text, view.omap)):
        if pred(i, ch):
            out.append(ch)
            om.append(o)
    return View("".join(out), tuple(om))
