"""
kasr.py - a line against its class reference (v3 §11 S7): align the symbols, report where they differ and map the
differing symbols to character spans in the book text (L0). A single missing or extra symbol is also a
print/OCR candidate (خطأ طباعي): logged, never applied. The reading is never changed.
"""
import difflib

from .khalili import l0_spans


def _shift_right(ref, i1, i2):
    """the position of an indel inside a run of one symbol is ambiguous; report the right-most one"""
    while i2 < len(ref) and i2 > i1 and ref[i2] == ref[i1]:
        i1, i2 = i1 + 1, i2 + 1
    return i1, i2


def align(line, ref):
    """-> [{"op": "delete"|"insert"|"replace", "ref_index", "expected", "found", "line_span": [first, last]}]
    delete = the line lacks symbol(s) of the reference; insert = the line has extra symbols."""
    ops = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ref, line, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        if tag == "delete":
            i1, i2 = _shift_right(ref, i1, i2)
            span = [max(0, j1 - 1), min(len(line) - 1, j1)]
        else:
            span = [j1, max(j1, j2 - 1)]
        ops.append({"op": {"delete": "delete", "insert": "insert", "replace": "replace"}[tag],
                    "ref_index": i1, "expected": ref[i1:i2], "found": line[j1:j2], "line_span": span})
    return ops


def kasr_report(line, ref, symbols, original):
    """-> {"differences": align(...), "kasr_spans_L0": [[start, end)], "single_symbol_fix", "typo_candidate"}"""
    diffs = align(line, ref)
    spans = []
    for d in diffs:
        first, last = d["line_span"]
        if d["op"] == "delete":
            first, last = max(0, first - 0), min(len(symbols) - 1, last + 1)
        spans += l0_spans(symbols, first, last, original)
    fix = None
    if len(diffs) == 1:
        d = diffs[0]
        if (d["op"] == "delete" and len(d["expected"]) == 1) or (d["op"] == "insert" and len(d["found"]) == 1) \
                or (d["op"] == "replace" and len(d["expected"]) == 1 and len(d["found"]) == 1):
            fix = {"op": d["op"], "ref_index": d["ref_index"]}
    return {"differences": diffs, "kasr_spans_L0": spans, "single_symbol_fix": fix,
            "typo_candidate": bool(fix and fix["op"] in ("delete", "insert"))}
