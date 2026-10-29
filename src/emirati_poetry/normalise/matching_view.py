"""to_matching_view: the one entry point for every matcher and for spelling normalisation (layers L1-L3).

The view is for comparing. original_text is never changed; a match is always reported as character
spans of the original through the offset map.
"""
from .. import config as _config
from . import layers
from .offsetmap import View, identity

ALL_LAYERS = ("L1", "L2", "L3", "L4", "L5")


def _fold_options(cfg):
    L = cfg["layers"]
    return dict(ya=L["ya"], ta_marbuta=L["ta_marbuta"], hamza_seat=L["hamza_seat"], collapse_run=L["collapse_run"])


def apply_layers(view, layer_names, cfg, dialect_folds=None):
    """Layers always run in the order L1..L5, whatever order the caller lists them in."""
    on = set(layer_names)
    if "L1" in on:
        view = layers.l1_unicode(view)
    if "L2" in on:
        view = layers.l2_diacritics(view)
        view = layers.collapse_spaces(view)
    if "L3" in on:
        view = layers.l3_orthography(view, **_fold_options(cfg))
    if "L4" in on:
        folds = dialect_folds if dialect_folds is not None else _config.load_toml(cfg["dialect"]["folds_file"])
        view = layers.l4_dialect(view, folds)
    if "L5" in on:
        view = layers.l5_compact(view)
    return view


def to_matching_view(text, layers=None, cfg=None, base=0, dialect_folds=None):
    """Return (view, offset_map): offset_map[i] is the index in `text` (plus `base`) of view[i]."""
    cfg = cfg or _config.load()
    names = cfg["layers"]["enabled"] if layers is None else layers
    v = apply_layers(identity(text, base), names, cfg, dialect_folds)
    return v.text, list(v.omap)
