"""exa-kit: A lightweight wrapper around the Exa API."""

from exa_kit.config import configure, get_defaults
from exa_kit.cost import get_session_total, reset_session_total

__all__ = [
    "search_highlights",
    "get_contents",
    "find_similar",
    "answer_with_citations",
    "configure",
    "get_session_total",
    "reset_session_total",
]


def search_highlights(query, **kwargs):
    from exa_kit.client import search_highlights as _search
    return _search(query, **kwargs)


def get_contents(urls, **kwargs):
    from exa_kit.client import get_contents as _get
    return _get(urls, **kwargs)


def find_similar(url, **kwargs):
    from exa_kit.client import find_similar as _find
    return _find(url, **kwargs)


def answer_with_citations(query, **kwargs):
    from exa_kit.client import answer_with_citations as _answer
    return _answer(query, **kwargs)
