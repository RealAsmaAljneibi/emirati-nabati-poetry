#!/usr/bin/env python3
"""scan_poem.py <poem_id> - print the DS03-v3 scan of one poem (references, naming, per-line verdicts). Read-only; no verse is printed
(lines are shown by hemistich_id with their Khalili string)."""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(os.path.dirname(HERE))
import ds03_scan_v3 as v3          # noqa: E402
import ds03_sync as sync           # noqa: E402


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: scan_poem.py <poem_id>")
    pid = sys.argv[1]
    hem, poems = sync.load_corpus("data/ds01/export")
    if pid not in poems:
        sys.exit(f"unknown poem {pid}")
    chosen = sync.chosen_readings([r for r in sync.read_jsonl("data/ds03/tables/readings.jsonl") if sync.is_gold(r)])
    chosen = {h: r for h, r in chosen.items() if hem.get(h, {}).get("poem_id") == pid}
    res = v3.scan_poems(chosen, {h: hem[h] for h in chosen}, poems, sync.recheck_ids()).get(pid)
    if not res:
        sys.exit("no readings for this poem")
    p = res["poem"]
    print(f"{pid}: baḥr {p['bahr'] or 'custom'} ({p['naming_status']}), ṭarooq ṣadr {p['tarooq_sadr']}, ʿajuz {p['tarooq_ajuz']}, "
          f"{p['bayt_form']}, rhyme {p['rhyme_structure']}, {p['poem_kind']}")
    for c, r in p["references"].items():
        print(f"  reference {c}: {r}   fit {p['fit_by_class'][c]}")
    for L in res["lines"]:
        v = L["verdict"]
        flags = ",".join(f["rule"] for f in L["rule_flags"])
        print(f"  {L['hemistich_id']:<18} {v['wazn']:<7} {v.get('reason') or '':<22} {flags:<6} {L['khalili']}")


if __name__ == "__main__":
    main()
