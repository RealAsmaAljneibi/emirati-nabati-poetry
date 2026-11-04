#!/usr/bin/env python3
"""
assign_groups.py - one group_id and one split per exchange (ADR-0002, decided 29 Oct 2026).

Poems that belong together share one group_id and therefore one split: versions of the same poem (riwaya) and
poems linked by an exchange (mujarah, mushakah, maradda; chains included: A answered by B, B answered by C is one
group). Every poem stays its own record with its own poem_id, poet and attribution; nothing is merged or dropped.
Reason: exchange poems share the rawi, the qafiya and usually the rhythm of the original, so a group split across
train and test would leak into rhyme, rhythm and retrieval evaluation.

Needs `make extract` and `make dialogue` first. Rewrites group_id, split and link_type of the DS01 poems sheet and
writes data/ds01/DS01_groups.csv and data/interim/logs/groups_report.txt. Safe to run again: the result depends
only on the DS01 rows, the links file and the DS03 workbook.

group_id is always the poem_id of one member. Poems the owner has already typed in the DS03 reading workbook keep
their split (the group id is chosen among its members so that it hashes to that split), so typing is never lost.

TODO(expert): ask Bu Nasser, in plain Arabic, what each type means and how to tell them apart:
  ما الفرق بين المشاكاة والمردّة والمجاراة والرواية؟ وكيف أعرف كل نوع عندما أقرأ القصيدة في الكتاب؟
"""
import argparse
import collections
import csv
import os

from openpyxl import load_workbook

from extract_poems import assign_split

LINK_TYPES = ("riwaya", "mujarah", "mushakah", "maradda")      # exactly these spellings, everywhere


def find(par, x):
    while par[x] != x:
        par[x] = par[par[x]]
        x = par[x]
    return x


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ds01", default="data/ds01/DS01_poems.xlsx")
    ap.add_argument("--links", default="data/ds01/DS01_dialogue_links.csv")
    ap.add_argument("--ds03", default="data/ds03/owner/prosodic_emirati_pronunciation.xlsx")
    ap.add_argument("--out", default="data/ds01/DS01_groups.csv")
    ap.add_argument("--report", default="data/interim/logs/groups_report.txt")
    a = ap.parse_args()

    wb = load_workbook(a.ds01)
    ws = wb["poems"]
    head = [c.value for c in ws[1]]
    col = {h: i for i, h in enumerate(head)}
    rows = {r[0].value: r for r in ws.iter_rows(min_row=2)}
    order = list(rows)
    poet = {p: rows[p][col["poet"]].value for p in order}
    links = {r["poem_id"]: r for r in csv.DictReader(open(a.links, encoding="utf-8"))}

    # who is grouped with whom: the same text (versions) and the exchange links
    par = {p: p for p in order}
    by_gid = collections.defaultdict(list)
    for p in order:
        by_gid[rows[p][col["group_id"]].value].append(p)
    riwaya = set()
    for members in by_gid.values():
        for m in members[1:]:
            par[find(par, m)] = find(par, members[0])
        if len(members) > 1 and not any(m in links and links[m]["relationship"] != "none" for m in members):
            riwaya.update(members)
    for r in links.values():
        for k in ("reply_to_poem_id", "emulates_poem_id", "follow_up_of_poem_id"):
            if r[k]:
                par[find(par, r["poem_id"])] = find(par, r[k])
    groups = collections.defaultdict(list)
    for p in order:
        groups[find(par, p)].append(p)

    # split before this decision: every poem alone (hash of its own id), versions of one text together
    first_of_text = {p: by_gid[rows[p][col["group_id"]].value][0] for p in order}
    before = {p: assign_split(first_of_text[p] if p in riwaya else p) for p in order}

    typed = {}
    if os.path.exists(a.ds03):
        for r in list(load_workbook(a.ds03, read_only=True)["poems"].values)[1:]:
            if r[0]:
                typed[r[0]] = r[1]

    def group_type(members):
        if all(m in riwaya for m in members):
            return "riwaya"
        rels = {links[m]["relationship"] for m in members if m in links}
        if rels & {"has_mujarah", "is_mujarah_of"}:
            return "mujarah"
        opener = next(m for m in members if m in links and links[m]["relationship"] == "initiates_dialogue")
        if opener.startswith("ZAY"):
            return links[opener]["exchange_type"]           # the section: mushakah (Zayed opens) or maradda
        book = collections.Counter(poet[p] for p in order if p[:3] == opener[:3]).most_common(1)[0][0]
        return "mushakah" if poet[opener] == book else "maradda"     # the diwan's poet opens, or the other poet does

    new_gid, new_type, conflicts = {}, {}, []
    for members in groups.values():
        if len(members) == 1:
            new_gid[members[0]] = members[0]
            continue
        want = {typed[m] for m in members if m in typed}
        if len(want) > 1:
            conflicts.append((members, sorted(want)))
        gid = next((m for m in members if not want or assign_split(m) in want), members[0])
        lt = group_type(members)
        assert lt in LINK_TYPES, (members, lt)
        for m in members:
            new_gid[m], new_type[m] = gid, lt

    for p in order:
        r = rows[p]
        r[col["group_id"]].value = new_gid[p]
        r[col["split"]].value = assign_split(new_gid[p])
        r[col["link_type"]].value = new_type.get(p)
    wb.save(a.ds01)

    after = {p: assign_split(new_gid[p]) for p in order}
    final = collections.defaultdict(list)
    for p in order:
        final[new_gid[p]].append(p)
    multi = {g: m for g, m in final.items() if len(m) > 1}
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["group_id", "link_type", "size", "split", "poem_ids", "poets", "similar_but_legitimate"])
        for g, m in multi.items():
            lt = new_type[m[0]]
            w.writerow([g, lt, len(m), after[g], " ".join(m), " | ".join(dict.fromkeys(poet[x] for x in m)),
                        lt != "riwaya"])         # exchange groups are never plagiarism positives

    # a poet whose other poems are all on another side: keeping the group together wins
    forced = []
    for g, m in multi.items():
        for who in dict.fromkeys(poet[x] for x in m):
            elsewhere = [p for p in order if poet[p] == who and p not in m]
            if elsewhere and not any(after[p] == after[g] for p in elsewhere):
                forced.append((g, new_type[m[0]], after[g], who, sorted({after[p] for p in elsewhere})))

    cnt = lambda d: dict(sorted(collections.Counter(d.values()).items()))
    lines = ["groups per link_type: " + str(dict(collections.Counter(new_type[m[0]] for m in multi.values()))),
             f"groups of more than one poem: {len(multi)}; largest group: {max(len(m) for m in multi.values())} poems; "
             f"poems in groups: {sum(len(m) for m in multi.values())}",
             f"split sizes (poems) before: {cnt(before)}  after: {cnt(after)}",
             f"poems whose split changed: {sum(before[p] != after[p] for p in order)}",
             f"DS03 workbook poems whose split changed: {sum(1 for p, s in typed.items() if p in after and after[p] != s)}",
             f"groups holding DS03 poems of different splits (cannot be kept both): {len(conflicts)}",
             f"cases where keeping a group together puts a poet on a side where none of their other poems are: {len(forced)}"]
    lines += [f"  {g} ({lt}, {sp}): {who} - other poems in {oth}" for g, lt, sp, who, oth in forced]
    os.makedirs(os.path.dirname(a.report), exist_ok=True)
    open(a.report, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
