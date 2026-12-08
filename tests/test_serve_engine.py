"""The local bridge between the interface and the engine (pipeline/serve_engine.py), over real HTTP: the six calls of
ui/src/engine/httpAdapter.ts answer with the EngineResponse shape, the interface origin is allowed, and /pronounce uses the
reading model when it is built. Text comes from the expert-notes fixtures (BN-NOTES-2026-11), the only verse allowed in tests."""
import json
import os
import sys
import threading
import urllib.request
from http.server import ThreadingHTTPServer

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "pipeline"))
import serve_engine as S  # noqa: E402

ROWS = [json.loads(l) for l in open(os.path.join(ROOT, "tests", "fixtures", "bn_notes_examples.jsonl"), encoding="utf-8")]
TEXT = f"{ROWS[0]['raw_text']}   {ROWS[1]['raw_text']}\n{ROWS[2]['raw_text']}   {ROWS[3]['raw_text']}"
UI = "http://localhost:5173"
ADAPTER_PATHS = {"/segment", "/rhythm", "/rhyme", "/normalise", "/pronounce", "/retrieve", "/poem", "/feedback", "/example"}   # ui/src/engine/httpAdapter.ts
MODEL = os.path.exists(os.path.join(S.ADAPTER, "adapter_config.json"))
CORPUS = os.path.exists(os.path.join(ROOT, "data", "ds01", "export", "poems.jsonl"))


@pytest.fixture(scope="module")
def url():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), S.Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}"
    srv.shutdown()


def post(url, path, body):
    req = urllib.request.Request(url + path, json.dumps(body).encode(), {"Content-Type": "application/json", "Origin": UI})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.loads(r.read()), r.headers.get("Access-Control-Allow-Origin")


def test_routes_match_the_interface_adapter():
    assert set(S.ROUTES) == ADAPTER_PATHS


def test_health_reports_the_reading_model(url):
    h = json.loads(urllib.request.urlopen(url + "/health").read())
    assert h["status"] == "ok" and h["readingModel"] == MODEL


@pytest.mark.parametrize("path", ["/segment", "/normalise"])
def test_rule_calls_answer_for_the_interface_origin(url, path):
    r, origin = post(url, path, {"text": TEXT})
    assert r["status"] == "ok" and r["engineVersion"] == S.VERSION and origin == UI


def test_segment_finds_two_verse_lines(url):
    r, _ = post(url, "/segment", {"text": TEXT})
    assert len(r["data"]["abyat"]) == 2 and all(b["ajuz"] for b in r["data"]["abyat"])


@pytest.mark.skipif(not MODEL, reason="reading model not built (pipeline/train_reading_model.py)")
def test_pronounce_uses_the_reading_model(url):
    r, _ = post(url, "/pronounce", {"text": TEXT})
    lines = r["data"]["phonetic"].split("\n")
    assert r["status"] == "ok" and len(lines) == 4 and all(any(c in S.MARKS for c in l) for l in lines)
    assert {e["ruleId"] for e in r["data"]["edits"]} == {"byt5_reading"}


@pytest.mark.skipif(not MODEL, reason="reading model not built (pipeline/train_reading_model.py)")
@pytest.mark.parametrize("path", ["/rhythm", "/rhyme"])
def test_unmarked_text_is_read_by_the_model_then_scanned(url, path):
    r, _ = post(url, path, {"text": TEXT})
    assert r["status"] == "ok" and "low_confidence" in r["data"]["flags"]


@pytest.mark.skipif(MODEL, reason="reading model is built")
def test_without_the_model_unmarked_text_is_refused(url):
    r, _ = post(url, "/rhythm", {"text": TEXT})
    assert r == {"status": "unavailable", "messageCode": "reading_model_not_built"}


@pytest.mark.skipif(not CORPUS, reason="DS01 export not present")
def test_retrieve_returns_poem_cards(url):
    # the lookup shows the poem from the local, git-ignored corpus; the server listens on 127.0.0.1 only (RIGHTS.md)
    r, _ = post(url, "/retrieve", {"query": ROWS[0]["raw_text"], "method": "bm25"})
    assert r["status"] == "ok"
    card = {"corpusId", "poet", "sourceId", "score", "method", "title", "sourceRef", "nAbyat", "firstBayt", "related", "story"}
    assert all(set(h) == card for h in r["data"]["hits"])


def test_errors_never_echo_the_text(url):
    r, _ = post(url, "/rhythm", {"text": "x" * (S.MAX_CHARS + 1)})
    assert r == {"status": "error", "messageCode": "input_too_long"}
