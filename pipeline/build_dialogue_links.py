#!/usr/bin/env python3
"""Links the Zayed vol. 2 exchange poems (poetic dialogue, مساجلة) and lists the poets.

Reads  data/ds01/DS01_poems.xlsx and data/ds01/DS01_sections.csv (the book section of each Zayed poem).
Writes data/ds01/DS01_dialogue_links.csv  one row per Zayed poem
       data/ds01/DS01_poets.csv           one row per poet, with the spellings met in the book

  المشاكاة (mushakah): Sheikh Zayed opens with a poem, another poet answers it.
                      Zayed's poem = initiates_dialogue; the answer = is_reply_to the Zayed poem.
  المردّة (maradda): the opposite. Another poet sends a poem, Zayed answers it.
                      The sender's poem = initiates_dialogue; Zayed's poem = is_reply_to the sender's poem.
Every opening poem has one answer, printed right after it (owner, 29 Oct 2026).

  المجاراة (mujarah): a homage or emulation, not a conversation. A poem keeps the rhythm and rhyme of an earlier poem,
                      often its words too. Poems of this section that end on the same rhyme form a family; the one
                      printed first is the original (`has_mujarah`) and each later one `is_mujarah_of` it
                      (`emulates_poem_id`). It is not a reply, so `reply_to_poem_id` stays empty.

The book prints the poems of an exchange one after the other, so a poem answers the poem printed just
before it, when the two are by different poets and end on the same rhyme. The links are read from that
order, and `rhyme_check` shows whether the endings agree. Nothing is invented: a poem with no partner stays
unlinked. Rows with `needs_review` are for the expert.

A reply or a mujarah keeps the rhythm and rhyme of the poem it answers or emulates, so the pair shares words and
rhyme words by rule. `expected_echo` is True for every poem in a link: the search and echo checks must never report
such a pair as copying or as a stolen duplicate (committee view, UC6).
"""
import argparse
import collections
import csv
import re

from openpyxl import load_workbook

import manual_review

SECTIONS = {"ثانياً: المشاكاة": "mushakah", "ثالثاً: المردّة": "maradda", "رابعاً: المجاراة": "mujarah"}
HONORIFICS = re.compile(r"^(?:ل|لـ)?(?:\s*(?:الشيخ|شيخ|الدكتور|دكتور|د\.|معالي|سعادة|الشاعر|الأستاذ|/|:))+\s*")
LINK_COLS = ["poem_id", "title", "poet", "poet_key", "section", "exchange_type", "relationship",
             "reply_to_poem_id", "emulates_poem_id", "thread_id", "expected_echo", "rhyme_check", "needs_review",
             "page_start", "addressee", "follow_up_of_poem_id", "partner_in_book", "partner_bayts_in_poem"]


def tashkeel_free(s):
    return re.sub(r"[^ء-ي ]", "", re.sub(r"[ً-ْـٰ]", "", str(s or ""))).strip()


def poet_key(name):
    """the poet's name without titles and the leading ل of a dedication; spellings of one poet may still differ"""
    s = " ".join(str(name or "").replace("/", " ").split())
    s = re.sub(r"^ل(?=عبد)", "", s)
    for _ in range(3):
        s = HONORIFICS.sub("", s).strip()
    s = re.sub(r"^ل(?=\S{3,}\s)", "", s) if s.startswith("لعبدالله") else s
    return " ".join(s.split())


def ending(hems):
    ends = [tashkeel_free(h)[-2:] for h in hems if tashkeel_free(h)]
    return collections.Counter(ends).most_common(1)[0][0] if ends else ""


def rhyme_check(a, b):
    if not a or not b:
        return "unknown"
    return "same_ending" if a == b else "same_final_letter" if a[-1] == b[-1] else "different_ending"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ds01", default="data/ds01/DS01_poems.xlsx")
    ap.add_argument("--labels", default="data/ds01/DS01_sections.csv")
    ap.add_argument("--out", default="data/ds01/DS01_dialogue_links.csv")
    ap.add_argument("--poets", default="data/ds01/DS01_poets.csv")
    a = ap.parse_args()

    wb = load_workbook(a.ds01, read_only=True)
    rows = list(wb["poems"].values)
    poems = [dict(zip(rows[0], r)) for r in rows[1:]]
    by_poem, sadr = collections.defaultdict(list), collections.defaultdict(list)
    for r in list(wb["hemistichs"].values)[1:]:
        (by_poem if r[3] == "ajuz" else sadr)[r[1]].append(r[4])
    section = {r["poem_id"]: r["raw_section"] for r in csv.DictReader(open(a.labels, encoding="utf-8"))}

    zay = [p for p in poems if p["poem_id"].startswith("ZAY")]
    is_zayed = lambda p: "زايد" in (p["poet"] or "")
    end = {p["poem_id"]: ending(by_poem[p["poem_id"]] or sadr[p["poem_id"]]) for p in zay}

    reply_to, note, rc = {}, collections.defaultdict(list), {}
    for prev, cur in zip(zay, zay[1:]):
        sec = section.get(cur["poem_id"])
        if sec not in SECTIONS or SECTIONS[sec] == "mujarah" or section.get(prev["poem_id"]) != sec \
                or is_zayed(prev) == is_zayed(cur):
            continue
        chk = rhyme_check(end[prev["poem_id"]], end[cur["poem_id"]])
        # mushakah: Zayed opens, the other poet answers. maradda is the opposite: the other poet sends, Zayed answers.
        # Every opening poem has one answer: a poem is answered by the one printed right after it.
        if SECTIONS[sec] == "mushakah" and not is_zayed(prev):
            continue
        if SECTIONS[sec] == "maradda" and is_zayed(prev):
            if chk != "different_ending":
                note[cur["poem_id"]].append(f"same rhyme as {prev['poem_id']}, Zayed's answer printed before it: "
                                            "a follow-up, not an answer to it; no Zayed answer is printed")
            continue
        reply_to[cur["poem_id"]] = prev["poem_id"]
        rc[cur["poem_id"]] = chk
        if chk == "different_ending":
            note[cur["poem_id"]].append("the rhyme endings differ: check that this poem answers the one before it")
    answered = set(reply_to.values())

    # mujarah: poems of the section that end on the same rhyme form a family; the first printed is the original and
    # each next poem follows the one printed before it (owner, 29 Oct 2026); follow-ups are not part of the family
    emulates, family_note, family_root = {}, collections.defaultdict(list), {}
    group = []
    forced = set(manual_review.ZAY_MUJARAH_PAIRS)
    mujarah = [p for p in zay if SECTIONS.get(section.get(p["poem_id"])) == "mujarah"
               and p["poem_id"] not in manual_review.ZAY_FOLLOW_UPS]
    for p in mujarah + [None]:
        if p is not None and group and (rhyme_check(end[group[0]["poem_id"]], end[p["poem_id"]]) == "same_ending"
                                        or (group[-1]["poem_id"], p["poem_id"]) in forced):
            group.append(p); continue
        for before, q in zip(group, group[1:]):
            emulates[q["poem_id"]] = before["poem_id"]
            family_root[q["poem_id"]] = group[0]["poem_id"]
            rc[q["poem_id"]] = rhyme_check(end[group[0]["poem_id"]], end[q["poem_id"]])
        group = [p] if p is not None else []
    emulated = set(emulates.values())

    def root(pid):
        while pid in reply_to:
            pid = reply_to[pid]
        return pid

    out = []
    for p in zay:
        pid, sec = p["poem_id"], section.get(p["poem_id"], "")
        kind = SECTIONS.get(sec, "none")
        if pid in emulates:
            rel = "is_mujarah_of"
        elif pid in emulated:
            rel = "has_mujarah"
        elif pid in reply_to:
            rel = "is_reply_to"
        elif pid in answered or (kind == "mushakah" and is_zayed(p)):
            rel = "initiates_dialogue"
        else:
            rel = "none"
        n = list(note[pid]) + family_note[pid]
        if kind != "none" and rel == "none":
            n.append("no partner poem found next to it in the book")
        if kind == "mushakah" and rel == "initiates_dialogue" and pid not in answered:
            n.append("Zayed's poem has no answer printed after it")
        if kind == "maradda" and is_zayed(p) and rel == "none":
            n.append("Zayed's poem answers no poem printed before it")
        linked = pid in reply_to or pid in answered or pid in emulates or pid in emulated
        out.append(dict(poem_id=pid, title=p["title"], poet=p["poet"], poet_key=poet_key(p["poet"]), section=sec,
                        exchange_type=kind, relationship=rel, reply_to_poem_id=reply_to.get(pid, ""),
                        emulates_poem_id=emulates.get(pid, ""),
                        thread_id=(family_root.get(pid) or emulates.get(pid) or root(pid)) if linked else "", expected_echo=linked,
                        rhyme_check=rc.get(pid, ""), needs_review="; ".join(dict.fromkeys(n)),
                        page_start=p.get("page_start") or "", addressee=""))
    # the owner's comments on the flagged Zayed rows
    for r in out:
        r.setdefault("follow_up_of_poem_id", "")
    zr = {r["poem_id"]: r for r in out}
    for pid, who in manual_review.ZAY_ADDRESSEE.items():
        zr[pid].update(addressee=who, needs_review="")
    for opener, answer in manual_review.ZAY_OPENS_IN_MARADDAH:
        zr[opener].update(exchange_type="mushakah", relationship="initiates_dialogue", thread_id=opener,
                          expected_echo=True, needs_review="")
        zr[answer].update(exchange_type="mushakah", relationship="is_reply_to", reply_to_poem_id=opener, thread_id=opener,
                          expected_echo=True, rhyme_check=rhyme_check(end[opener], end[answer]), needs_review="")
    for later, earlier in manual_review.ZAY_FOLLOW_UPS.items():
        zr[later].update(follow_up_of_poem_id=earlier, thread_id=zr[earlier]["thread_id"], expected_echo=True,
                         rhyme_check=rhyme_check(end[earlier], end[later]), needs_review="")
        if zr[later]["relationship"] == "none":
            zr[later].update(relationship="is_follow_up_of", exchange_type=zr[earlier]["exchange_type"])
        for r in out:                        # its own answer joins the same thread
            if r["reply_to_poem_id"] == later:
                r["thread_id"] = zr[later]["thread_id"]
    for pid in manual_review.ZAY_FLAG_CLEARED:
        zr[pid]["needs_review"] = ""
    # Bin Mitrif / Tannaf: pairs printed next to each other (context lines, see manual_review.EXCHANGE_PAIRS) and the
    # poems the context line directs "يسندها على" another poet (opening mushakah, answer expected from the addressee)
    by_id = {p["poem_id"]: p for p in poems}
    order = [p["poem_id"] for p in poems]
    for p in poems:
        if p["poem_id"][:3] in ("MIT", "TAN"):
            end[p["poem_id"]] = ending(by_poem[p["poem_id"]] or sadr[p["poem_id"]])
    extra = {}

    def row(pid, **kw):
        p = by_id[pid]
        r = extra.setdefault(pid, dict(poem_id=pid, title=p["title"], poet=p["poet"], poet_key=poet_key(p["poet"]),
                                       section="", exchange_type="none", relationship="none", reply_to_poem_id="",
                                       emulates_poem_id="", thread_id="", expected_echo=False, rhyme_check="",
                                       needs_review="", page_start=p.get("page_start") or "", addressee="",
                                       follow_up_of_poem_id=""))
        notes = kw.pop("note", "")
        r.update(kw)
        r["needs_review"] = "; ".join(x for x in dict.fromkeys([*r["needs_review"].split("; "), notes]) if x)
        return r

    for first, second, kind, why in manual_review.EXCHANGE_PAIRS:
        f, s2 = by_id[first], by_id[second]
        problems = [why] if why.startswith("TODO") else []      # other notes only explain the pair (see manual_review)
        if order.index(second) != order.index(first) + 1:
            problems.append("the two poems are not printed next to each other")
        if poet_key(f["poet"]) == poet_key(s2["poet"]):
            problems.append("both carry the same poet in DS01")
        rc2 = rhyme_check(end[first], end[second])
        if rc2 != "same_ending" and "rhyme" not in why:
            problems.append(f"rhyme check: {rc2}")
        mj = kind == "mujarah"
        if first in extra and extra[first]["relationship"] in ("is_reply_to", "is_mujarah_of"):
            thread = extra[first]["thread_id"]          # second round: the answer is itself answered
            row(first, expected_echo=True)
        else:
            thread = first
            row(first, exchange_type="mujarah" if mj else "mushakah",
                relationship="has_mujarah" if mj else "initiates_dialogue", thread_id=first, expected_echo=True,
                rhyme_check=rc2)
        row(second, exchange_type="mujarah" if mj else "maradda", relationship="is_mujarah_of" if mj else "is_reply_to",
            reply_to_poem_id="" if mj else first, emulates_poem_id=first if mj else "", thread_id=thread,
            expected_echo=True, rhyme_check=rc2, note="; ".join(problems))
    for pid, who in manual_review.ADDRESSEE.items():
        r = row(pid, exchange_type="mushakah", relationship="initiates_dialogue", thread_id=pid, expected_echo=True,
                addressee=who)
        r["needs_review"] = ""            # owner confirmed the addressee; the answer is not identifiable in the book
    for pid, (who, note) in manual_review.MISSING_PARTNER.items():
        row(pid, exchange_type="maradda", relationship="is_reply_to", thread_id=pid, expected_echo=True, addressee=who,
            note=f"partner poem not in the book{': ' + note if note else ''}")["needs_review"] = ""
    out.extend(extra.values())
    # the partner of an opener or a reply is absent from the book when no poem answers it / it answers (owner, 31 Oct 2026)
    answered = {r["reply_to_poem_id"] for r in out if r["reply_to_poem_id"]}
    for r in out:
        r["partner_in_book"] = ""
        r.setdefault("partner_bayts_in_poem", "")
        if r["relationship"] == "initiates_dialogue" and r["poem_id"] not in answered:
            r["partner_in_book"] = "no"
        elif r["relationship"] == "is_reply_to" and not r["reply_to_poem_id"]:
            r["partner_in_book"] = "no"
        if r["poem_id"] in manual_review.PARTNER_BAYT_INSIDE:      # one bayt of the partner is printed inside this poem
            r["partner_in_book"] = "partial"
            r["partner_bayts_in_poem"] = " ".join(str(b) for b in manual_review.PARTNER_BAYT_INSIDE[r["poem_id"]])
    # addressee of a mushakah or maradda: the poet named under the title of its partner poem, printed just before or
    # after it (owner, 30 Oct 2026). A reply addresses the poem it answers, an opening poem the poet who answers it,
    # a follow-up the poet of the earlier poem. The owner's addressees (يسندها على) are kept.
    answer_of = {r["reply_to_poem_id"]: r["poem_id"] for r in out if r["reply_to_poem_id"]}
    for r in out:
        if r["exchange_type"] not in ("mushakah", "maradda") or r["addressee"]:
            continue
        partner = r["reply_to_poem_id"] or answer_of.get(r["poem_id"]) or r["follow_up_of_poem_id"]
        if not partner:
            continue
        problems = []
        if poet_key(by_id[partner]["poet"]) == r["poet_key"]:
            problems.append(f"addressee: {partner} carries the same poet")
        elif abs(order.index(partner) - order.index(r["poem_id"])) != 1:
            problems.append(f"addressee: {partner} is not printed next to it")
        if problems:
            r["needs_review"] = "; ".join(x for x in [r["needs_review"], *problems] if x)
        else:
            r["addressee"] = by_id[partner]["poet"]
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=LINK_COLS, restval=""); w.writeheader(); w.writerows(out)

    # poets of the whole dataset
    spell = collections.defaultdict(collections.Counter)
    secs = collections.defaultdict(collections.Counter)
    roles = collections.defaultdict(collections.Counter)
    link = {r["poem_id"]: r for r in out}
    for p in poems:
        k = poet_key(p["poet"])
        if not k:
            continue
        spell[k][p["poet"]] += 1
        secs[k][section.get(p["poem_id"], p["poem_id"][:3])] += 1
        if p["poem_id"] in link:
            rel = link[p["poem_id"]]["relationship"]
            roles[k]["is_reply_to" if rel == "is_follow_up_of" else rel] += 1
    named = collections.defaultdict(int)       # poets the context lines name whose poems are not in the data
    for r in out:
        k = poet_key(r["addressee"])
        if k and k not in spell and r["partner_in_book"] in ("no", "partial"):
            named[k] += 1
    with open(a.poets, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["poet_key", "n_poems", "spellings_in_book", "sections_or_books", "initiates_dialogue",
                    "is_reply_to", "has_mujarah", "is_mujarah_of", "note"])
        for k, c in sorted(spell.items(), key=lambda kv: -sum(kv[1].values())):
            sp = " | ".join(s for s, _ in c.most_common())
            like = [o for o in spell if o != k and o.split()[0] == k.split()[0] and o.split()[-1] == k.split()[-1]]
            w.writerow([k, sum(c.values()), sp, " | ".join(f"{s} ({n})" for s, n in secs[k].most_common()),
                        roles[k]["initiates_dialogue"], roles[k]["is_reply_to"], roles[k]["has_mujarah"],
                        roles[k]["is_mujarah_of"],
                        "; ".join(x for x in ["TODO(expert): several spellings, confirm they are one poet" if len(c) > 1 else "",
                                              f"TODO(expert): same poet as {' / '.join(like)}?" if like else ""] if x)])
    with open(a.poets, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        for k, n in sorted(named.items()):
            w.writerow([k, 0, k, "named in a context line", 0, 0, 0, 0, f"no poem in DS01; named by {n} poem(s) as the poet addressed or answered"])
    # the same two tables in one workbook for reading and review
    from openpyxl import Workbook
    wbo = Workbook(); ws = wbo.active; ws.title = "links"
    ws.append(LINK_COLS)
    for r in out:
        ws.append([r[c] for c in LINK_COLS])
    wp = wbo.create_sheet("poets")
    for r in csv.reader(open(a.poets, encoding="utf-8")):
        wp.append(r)
    for sh in (ws, wp):
        sh.sheet_view.rightToLeft = True
        sh.freeze_panes = "B2"
    wbo.save(a.out.replace(".csv", ".xlsx"))
    n_reply = sum(1 for r in out if r["relationship"] == "is_reply_to")
    n_muj = sum(1 for r in out if r["relationship"] == "is_mujarah_of")
    print(f"{len(zay)} Zayed poems + {len(manual_review.ADDRESSEE)} addressed poems: {n_reply} replies and {n_muj} mujarah links in "
          f"{len({r['thread_id'] for r in out if r['thread_id']})} families, {sum(1 for r in out if r['needs_review'])} "
          f"for review; {len(spell)} poets -> {a.out}, {a.poets}, {a.out.replace('.csv', '.xlsx')}")


if __name__ == "__main__":
    main()
