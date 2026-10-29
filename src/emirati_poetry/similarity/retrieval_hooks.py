"""Interface only. The verse-retrieval skill's BM25 and frozen-embedding search plug in here; nothing is built in this module."""
from typing import Protocol


class CandidateSource(Protocol):
    """Anything that can propose source poems for a query: BM25, frozen embeddings, a future online index."""

    def candidates(self, query_text: str, k: int) -> list:
        """Return [(source_poem_id, retrieval_score)], best first."""
        ...


def as_candidate_filter(source: CandidateSource, k: int):
    """Adapter: restrict a matcher's sources to the first k candidates of a retrieval backend."""
    def allowed(query_doc):
        return {sid for sid, _ in source.candidates(query_doc.text, k)}
    return allowed
