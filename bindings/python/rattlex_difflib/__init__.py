"""CPython difflib API. Load the matcher and rendering adapters on demand."""

__all__ = [
    "get_close_matches",
    "ndiff",
    "restore",
    "SequenceMatcher",
    "Differ",
    "IS_CHARACTER_JUNK",
    "IS_LINE_JUNK",
    "context_diff",
    "unified_diff",
    "diff_bytes",
    "HtmlDiff",
    "Match",
]

_MATCHER = ("SequenceMatcher", "Match", "get_close_matches")
_PRIVATE = ("_mdiff", "_check_types", "_format_range_context", "_format_range_unified")


def __getattr__(name):
    if name == "_native":
        from importlib import import_module

        return import_module("._native", __name__)
    if name in _MATCHER:
        from . import _matcher as source
    elif name in __all__ or name in _PRIVATE:
        from . import _formats as source
    else:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    value = getattr(source, name)
    globals()[name] = value
    return value


def __dir__():
    return sorted(set(globals()).union(__all__))
