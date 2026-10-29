import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DEFAULT = Path(__file__).with_name("matching.toml")


def load(path=None):
    with open(path or DEFAULT, "rb") as f:
        return tomllib.load(f)


def load_toml(rel):
    p = ROOT / rel
    if not p.exists():
        return {}
    with open(p, "rb") as f:
        return tomllib.load(f)
