"""Guardrail: the project spells the term "gharadh", never "gharad" (not followed by "h").

Scans file names, text files and the string tables of .xlsx/.docx files under the repo
(skipping .git, .venv, data/ and docs/diwans/ which are untracked inputs/outputs, and
docs/prompts/, whose prompts quote the old spelling when instructing the rename).
The Arabic غرض is untouched by this rule.
"""
import re
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BAD = re.compile(r"gharad(?!h)", re.IGNORECASE)
SKIP_PREFIXES = ("docs/prompts/", "docs/archive/sessions/", "tests/guardrails/test_naming.py")
ZIP_PARTS = ("xl/sharedStrings.xml", "word/document.xml")


def _tracked_files():
    out = subprocess.run(
        ["git", "ls-files", "-co", "--exclude-standard"],
        cwd=ROOT, capture_output=True, text=True, check=True,
    ).stdout.splitlines()
    return [p for p in out if not p.startswith(SKIP_PREFIXES) and (ROOT / p).is_file()]


def _hits():
    hits = []
    for rel in _tracked_files():
        if BAD.search(rel):
            hits.append(f"{rel} (file name)")
        path = ROOT / rel
        if path.suffix in {".xlsx", ".docx"}:
            with zipfile.ZipFile(path) as z:
                for part in ZIP_PARTS:
                    if part in z.namelist() and BAD.search(z.read(part).decode("utf-8", "ignore")):
                        hits.append(f"{rel}:{part}")
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for n, line in enumerate(text.splitlines(), 1):
            if BAD.search(line):
                hits.append(f"{rel}:{n}")
    return hits


def test_no_old_gharad_spelling():
    hits = _hits()
    assert not hits, 'Use "gharadh", not "gharad":\n' + "\n".join(hits)
