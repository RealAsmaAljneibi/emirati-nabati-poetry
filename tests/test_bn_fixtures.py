"""The example verses of Bu Nasser's notes (BN-NOTES-2026-11, pp. 13-14) as fixtures. A row is used only when its status is
confirmed (the owner confirms the transcription and fills `reading`). A confirmed row that does not match its named baḥr is a
FINDING for Bu Nasser, never a reason to tune the engine."""
import json
import os

import pytest

from emirati_poetry.wazn import khalili, phonotactics

PATH = os.path.join(os.path.dirname(__file__), "fixtures", "bn_notes_examples.jsonl")
ROWS = [json.loads(l) for l in open(PATH, encoding="utf-8")]
CONFIRMED = [r for r in ROWS if r["status"] == "confirmed" and r["reading"]]


def test_fixture_file_is_complete_and_all_drafts_until_the_owner_confirms():
    assert len(ROWS) == 32 and {r["page"] for r in ROWS} == {13, 14}
    assert {r["position"] for r in ROWS} == {"sadr", "ajuz"}
    assert all(set(r) >= {"source_id", "page", "bahr_as_named", "bayt_form", "bayt_no", "position", "raw_text", "reading", "status"} for r in ROWS)
    assert all(r["source_id"] == "BN-NOTES-2026-11" for r in ROWS)
    assert all(r["status"] in ("draft", "confirmed") for r in ROWS)


@pytest.mark.skipif(not CONFIRMED, reason="no fixture row is confirmed yet: the owner has to confirm the transcriptions")
@pytest.mark.parametrize("row", CONFIRMED, ids=lambda r: f"p{r['page']}-{r['bahr_as_named']}-{r['bayt_no']}-{r['position']}")
def test_confirmed_example_scans_without_rule_flags(row):
    k = khalili.scan_symbols(row["reading"], row["raw_text"])
    assert k is not None and not [f for f in phonotactics.check(k["khalili"], k["symbols"]) if f["rule"] in ("R1", "R2")]
