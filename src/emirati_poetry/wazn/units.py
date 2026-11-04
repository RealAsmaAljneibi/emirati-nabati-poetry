"""
units.py - the asbab and awtad of v3 §6, exactly as in the notes, and nothing else.
  sabab_khafif /0 · sabab_thaqil // (validation) · watad_majmu //0 · watad_mafruq /0/ (validation) ·
  fasila_sughra ///0 and fasila_kubra ////0 (never occur: R1) · sabab_mudhal /00.
`//00` is "watad_majmu + extra_sakin" (no name is invented, v3 §6).
"""
ABBREV = {"sabab_khafif": "س.خ", "watad_majmu": "و.م", "sabab_mudhal": "س.م", "extra_sakin": "+ساكن"}
FORBIDDEN = ("fasila_sughra", "fasila_kubra")


def parse(khalili):
    """greedy tiling of a Khalili string -> [{"unit", "span": [first, last]}], or None if it does not tile (R1 breakage)."""
    s, i, out = khalili, 0, []
    while i < len(s):
        if s.startswith("//0", i):
            out.append({"unit": "watad_majmu", "span": [i, i + 2]})
            i += 3
            if i < len(s) and s[i] == "0":
                out.append({"unit": "extra_sakin", "span": [i, i]})
                i += 1
        elif s.startswith("/00", i):
            out.append({"unit": "sabab_mudhal", "span": [i, i + 2]})
            i += 3
        elif s.startswith("/0", i):
            out.append({"unit": "sabab_khafif", "span": [i, i + 1]})
            i += 2
        else:
            return None
    return out


def tile_check(khalili, units):
    """True when the units cover the string exactly, in order, with only the names of v3 §6 (+ extra_sakin)."""
    names = set(ABBREV) | {"sabab_thaqil", "watad_mafruq"}
    pos = 0
    for u in units or []:
        if u["unit"] not in names or u["span"][0] != pos:
            return False
        pos = u["span"][1] + 1
    return pos == len(khalili)


def arabic(units):
    """display: "س.خ س.خ و.م" (extra_sakin joins the unit before it)"""
    out = []
    for u in units or []:
        if u["unit"] == "extra_sakin" and out:
            out[-1] += ABBREV["extra_sakin"]
        else:
            out.append(ABBREV.get(u["unit"], u["unit"]))
    return " ".join(out)
