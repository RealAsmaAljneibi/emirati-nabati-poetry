# legacy/ — the retired 2s/3s scan (ADR-0007, 3 Nov 2026)

`scan2s3s.py`, `pattern2s3s.py` and `meters2s3s.py` are the scan that cut the Khalili string into 2s and 3s, applied divider rules
and chose Pattern A/B. Bu Nasser does not prefer it; it was dropped project-wide (docs/expert-rulings.md, 3 Nov 2026). The engine
does not use it. Kept for history only (git history is not rewritten); `tests/` holds the tests of the new engine
(`src/emirati_poetry/wazn/`). The old tests are in `legacy/tests/` and no longer run.
