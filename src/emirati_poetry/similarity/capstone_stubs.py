"""Capstone hooks (Phase 2). Interfaces and TODOs only. Do not build here without the owner's decision."""
from .schema import Matcher


class ParaphraseMatcher(Matcher):
    """TODO(capstone): synonym / paraphrase detection; candidates from retrieval, rerank with a cross-encoder.
    Must return the same Match schema; spans point into original_text like every other matcher."""
    name = "paraphrase"


class OnlineSourceIndex(Matcher):
    """TODO(capstone): fingerprint index of online sources. Route undecided. Any source not listed in RIGHTS.md
    goes through quarantine first (heritage-provenance-and-rights)."""
    name = "online"


def evidence_report(matches):
    """TODO(capstone): similarity evidence report UI (highlighted spans, source list, exclusions, human decision)."""
    raise NotImplementedError
