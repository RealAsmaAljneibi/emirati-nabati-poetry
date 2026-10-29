"""One result schema for every matcher, present and future (paraphrase, online sources)."""
from dataclasses import asdict, dataclass, field

# span = {"poem_id", "hemistich_id", "start", "end"}: character offsets in that hemistich's original_text
RELATION_LABELS = (
    "unlabelled", "riwaya_variant", "known_exchange", "quoted_in_exchange", "possible_exchange",
    "self_reuse", "formulaic", "concern", "below_threshold",
)


@dataclass
class Match:
    query_id: str
    source_id: str
    matcher: str
    score: float
    spans_query: list = field(default_factory=list)
    spans_source: list = field(default_factory=list)
    relation_label: str = "unlabelled"
    excluded: bool = False
    exclusion_reason: str = ""

    def to_dict(self):
        return asdict(self)


class Matcher:
    """Capstone matchers (paraphrase, online index) implement the same two methods."""
    name = "matcher"

    def add(self, doc):
        raise NotImplementedError

    def query(self, doc):
        raise NotImplementedError


def h64(s):
    import hashlib
    return int.from_bytes(hashlib.blake2b(s.encode("utf-8"), digest_size=8).digest(), "big")
