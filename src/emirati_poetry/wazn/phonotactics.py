"""
phonotactics.py - the hard checks of v3 §5 on a Khalili string. Flags for the owner, never edits.
R1  no "///" (at most two moving letters in a row, counted across words)
R2  "00" only at the end of a word or the end of the shatr
R3  the first letter of a shatr is moving (Bu Nasser, 6 Nov 2026, rule 2)
F1  the shatr ends on a moving letter
`symbols` (from khalili.scan_symbols) supplies the word boundaries; without it, R2 treats the string as one word.
Callable from the dialect skill to prune candidate readings (only when the line has no confirmed reading).
"""
RULES = ("R1", "R2", "R3", "F1")


def check(khalili, symbols=None):
    """-> [{"rule": "R1"|"R2"|"R3"|"F1", "symbol_span": [first, last]}]"""
    flags, s, n = [], khalili or "", len(khalili or "")
    word = [x["word"] for x in symbols] if symbols else [0] * n
    if n and s[0] == "0":
        flags.append({"rule": "R3", "symbol_span": [0, 0]})
    i = s.find("///")
    while i != -1:
        flags.append({"rule": "R1", "symbol_span": [i, i + 2]})
        i = s.find("///", i + 1)
    for i in range(n - 1):
        if s[i] == "0" and s[i + 1] == "0":
            ends_word = i + 1 == n - 1 or word[i + 2] != word[i + 1]
            if not ((word[i] == word[i + 1] and ends_word) or i + 1 == n - 1):
                flags.append({"rule": "R2", "symbol_span": [i, i + 1]})
    if n and s[-1] == "/":
        flags.append({"rule": "F1", "symbol_span": [n - 1, n - 1]})
    return flags
