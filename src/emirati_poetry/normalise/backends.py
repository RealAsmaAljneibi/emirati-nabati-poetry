"""Optional CAMeL Tools backend for layers L1-L3 (text only, no offset map). Not a dependency: used for a comparison test."""
from typing import Protocol


class TextNormaliser(Protocol):
    def __call__(self, text: str) -> str: ...


def camel_available():
    try:
        import camel_tools.utils.normalize  # noqa: F401
        return True
    except ImportError:
        return False


def camel_l1_l3(text):
    """CAMeL's counterpart of our L2 + the alef / alef-maksura / teh-marbuta part of L3, for comparison only."""
    from camel_tools.utils.dediac import dediac_ar
    from camel_tools.utils.normalize import (normalize_alef_ar, normalize_alef_maksura_ar,
                                             normalize_teh_marbuta_ar, normalize_unicode)
    return normalize_teh_marbuta_ar(normalize_alef_maksura_ar(normalize_alef_ar(dediac_ar(normalize_unicode(text)))))
