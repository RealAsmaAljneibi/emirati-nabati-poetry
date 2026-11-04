"""
pattern.py - the poem-level step of the scan: which 2/3 pattern(s) a poem is on and which taf'ila division is right.

Owner ruling 2 (30 Oct 2026): a balanced poem has at most TWO patterns. A 2/3 sequence can often be cut into taf'ilat in
more than one valid way; the cut is chosen per POEM, never per line.
  Pattern A   every sadr and every ajuz has the same 2/3 sequence.
  Pattern B   every sadr has one sequence and every ajuz has one (different) sequence.
  Mashtour    one pattern for all lines (the single position "mashtour"; always pattern A).
Matching is EXACT on the 2/3 sequence. No zihaf allowance is invented. The only variation the Expert Rules name at a
position is the pause form of the 4th template of the Hilali (section 3.4); its 3-2-2 form is the same sequence as the
parent baḥr in the meter table, so it needs no rule here.

Input is numbers only (the sounds of a line); no verse text is read. A line whose reading is incomplete (flagged by the
caller) is compared with the blueprint and shown, but never votes for it.
"""
from collections import Counter

from meters2s3s import BY_CODE, BY_FLAT, FINAL_ONLY, GROUP1, GROUP2, MAJZU, MASHTOUR, MUBTAKAR, MUTAFARRI, TAFILAT, TAMM

# canonical baḥr (13) > derived wazn > majzu' / mashtour > innovated wazn > custom
CATEGORY_RANK = {TAMM: 0, MUTAFARRI: 1, MAJZU: 2, MASHTOUR: 2, MUBTAKAR: 3, "custom": 4}
MAX_PATTERNS = 2


def tafilat_options(numbers):
    """EVERY valid division of the 2/3 sequence into the 8 taf'ilat, as lists of names.
    Group 1 (starts with 2): every template starts with 2 (a divider is never placed before a 3).
    Group 2 (starts with 3): every template starts with 3 (a divider before each 3; a lone 3 joins the next 3 as 3-3).
    The one mixed-group meter (المضطرد) is added from the meter table. Named meter's own cut comes first, then the
    divisions with fewer templates."""
    numbers = tuple(numbers or ())
    if not numbers or any(x not in (2, 3) for x in numbers):
        return []
    allowed = [(n, TAFILAT[n]) for n in (GROUP1 if numbers[0] == 2 else GROUP2)]
    closing = [(n, TAFILAT[n]) for n in FINAL_ONLY] if numbers[0] == 2 else []      # فاع: last template only (book S1)
    memo = {}

    def tile(i):
        if i == len(numbers):
            return [[]]
        if i not in memo:
            memo[i] = [[n] + rest for n, t in allowed if numbers[i:i + len(t)] == t for rest in tile(i + len(t))]
            memo[i] += [[n] for n, t in closing if numbers[i:] == t]
        return memo[i]

    options = sorted(tile(0), key=len)
    named = BY_FLAT.get(numbers)
    if named:
        cut = list(named["tafilat"])
        options = [cut] + [o for o in options if o != cut]
    return options


def meter_of(numbers):
    """{category, name, parent_bahr, division} of a sequence: the meter table, else custom with the fewest-template cut."""
    numbers = tuple(numbers or ())
    m = BY_FLAT.get(numbers)
    if m:
        return {"category": m["category"], "name": m["name"], "parent_bahr": m["parent_bahr"], "division": list(m["tafilat"])}
    options = tafilat_options(numbers)
    return {"category": "custom", "name": None, "parent_bahr": None, "division": options[0] if options else None}


def _variants(line):
    """a line's ways of being heard: [(sequence, licences)], strict first. Lines without licence variants: the strict one."""
    v = line.get("variants")
    if v:
        return [(tuple(seq), lic) for seq, lic in v]
    return [(tuple(line["sounds"]), [])] if line.get("sounds") else []


def _best(lines):
    """The sequence that the most lines can be heard as (strictly or under a line licence); a tie goes to the one more
    lines have strictly, then to the higher-ranked meter, then to the one seen first. -> (seq, count)"""
    heard = [{seq for seq, _ in _variants(l)} for l in lines]
    strict = Counter(_variants(l)[0][0] for l in lines if _variants(l))
    order = list(dict.fromkeys(seq for l in lines for seq, _ in _variants(l)))
    if not order:
        return None, 0
    support = Counter(seq for h in heard for seq in h)
    pick = min(order, key=lambda s: (-support[s], -strict[s], CATEGORY_RANK[meter_of(s)["category"]], order.index(s)))
    return pick, support[pick]


def choose_blueprints(lines):
    """lines: [{"position", "sounds", "votes", "variants"?}]. -> (pattern "A"|"B"|None, {position: sequence}).
    A: the best single sequence for all lines. B: the best sequence per position, when the sadr lines and the ajuz lines
    each agree on a DIFFERENT sequence and that explains more lines than A. B is as valid as A (owner, 3 Nov 2026): no
    extra cost is charged for it."""
    voters = [l for l in lines if l.get("votes") and l.get("sounds")]
    if not voters:
        return None, {}
    positions = list(dict.fromkeys(l["position"] for l in voters))
    a_seq, a_score = _best(voters)
    per = {p: _best([l for l in voters if l["position"] == p]) for p in positions}
    b_score = sum(c for _, c in per.values())
    if len(positions) == 2 and b_score > a_score and len({s for s, _ in per.values()}) > 1:
        return "B", {p: s for p, (s, _) in per.items()}
    return "A", {p: a_seq for p in positions}


def darb_fit(variants, plan, division):
    """Poem licence (book S1:2694): the line matches the blueprint up to its last taf'ila and ends on another taf'ila.
    -> the line licences used plus "darb", or None."""
    if not division:
        return None
    keep = len(plan) - len(TAFILAT[division[-1]])
    endings = {t for n, t in TAFILAT.items()}
    for seq, lic in variants:
        if keep > 0 and list(seq[:keep]) == list(plan[:keep]) and tuple(seq[keep:]) in endings and tuple(seq) != tuple(plan):
            return lic + [{"licence": "darb", "index": None}]
    return None


def departure(sounds, plan):
    """The first sound that differs from the blueprint: {index, expected, found}; None expected / found = line ended."""
    sounds, plan = list(sounds), list(plan)
    k = next((i for i, (a, b) in enumerate(zip(sounds, plan)) if a != b), min(len(sounds), len(plan)))
    return {"index": k, "expected": plan[k] if k < len(plan) else None, "found": sounds[k] if k < len(sounds) else None}


def closest_option(options, division):
    """For a line that departs from the poem: its own division that keeps the most leading taf'ilat of the poem's
    division (the poem's cut as far as the line allows); a tie goes to fewer templates. None if it has no division."""
    if not options:
        return None
    division = division or []

    def shared(o):
        return next((k for k, (a, b) in enumerate(zip(o, division)) if a != b), min(len(o), len(division)))
    return max(options, key=lambda o: (shared(o), -len(o)))


def analyse_poem(lines, verse_structure="shatrayn"):
    """lines: [{"id", "position", "sounds" (list or None), "votes" (bool)}] for the lines that have a reading.
    -> {"pattern", "blueprints" {position: seq}, "meters" {position: meter dict}, "lines" {id: result},
        "lines_read", "lines_fitting", "provisional"}
    A line result: {"sounds", "options", "fits" True|False|None, "licences" [{licence, index}] that make it fit
    (empty when it fits strictly), "departs" {index, expected, found}|None,
    "tafilat" the poem's division when the line fits else None,
    "tafilat_line" the line's own division closest to the poem's when it departs (closest_option), else None}."""
    if verse_structure == "mashtour":
        lines = [{**l, "position": "mashtour"} for l in lines]
    pattern, bp = choose_blueprints(lines)
    assert len(set(bp.values())) <= MAX_PATTERNS
    meters = {p: meter_of(s) for p, s in bp.items()}
    out, fitting = {}, 0
    for l in lines:
        sounds = list(l["sounds"] or [])
        plan = bp.get(l["position"])
        res = {"sounds": sounds, "options": tafilat_options(sounds), "fits": None, "departs": None, "tafilat": None,
               "tafilat_line": None, "position": l["position"], "licences": []}
        if sounds and plan:
            variants = _variants(l)
            used = next((lic for seq, lic in variants if list(seq) == list(plan)), None)
            if used is None:
                used = darb_fit(variants, plan, meters[l["position"]]["division"])
            res["fits"] = used is not None
            if res["fits"]:
                res["licences"] = used
                res["tafilat"] = meters[l["position"]]["division"]
                fitting += 1
            else:
                res["departs"] = departure(sounds, plan)
                res["tafilat_line"] = closest_option(res["options"], meters[l["position"]]["division"])
        out[l["id"]] = res
    return {"pattern": pattern, "blueprints": bp, "meters": meters, "lines": out, "lines_read": len(lines),
            "lines_fitting": fitting, "provisional": len(lines) < 3}


def meter_label(analysis, key):
    """Poem-level meter text for the poems sheet / poem_labels.csv. If sadr and ajuz are different meters, both are
    reported (sadr first); `key` is category | name | parent_bahr."""
    seen = []
    for pos in ("sadr", "ajuz", "mashtour"):
        m = analysis["meters"].get(pos)
        if m is None:
            continue
        v = m[key] or ("custom" if key in ("category", "name") else "")
        if v and v not in seen:
            seen.append(v)
    if key == "name" and seen == ["custom"]:
        return ""                                          # no named meter at all: the name stays empty
    return " + ".join(seen)
