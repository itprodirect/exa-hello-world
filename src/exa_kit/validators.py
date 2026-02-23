"""Input validators for exa-kit."""

import re

from exa_kit.config import MAX_NUM_RESULTS


def validate_query(q: str) -> str:
    if not isinstance(q, str):
        raise ValueError("Query must be a string.")
    q = q.strip()
    if len(q) < 2:
        raise ValueError("Query must be at least 2 characters.")
    if len(q) > 1000:
        raise ValueError("Query must be at most 1000 characters.")
    return q


def validate_urls(urls: list) -> list:
    if not isinstance(urls, list) or len(urls) == 0:
        raise ValueError("URLs must be a non-empty list.")
    if len(urls) > 10:
        raise ValueError("At most 10 URLs allowed.")
    pattern = re.compile(r"^https?://")
    for url in urls:
        if not isinstance(url, str) or not pattern.match(url):
            raise ValueError(f"Invalid URL (must start with http:// or https://): {url!r}")
    return urls


def validate_num_results(n: int, max_override: int | None = None) -> int:
    ceiling = max_override if max_override is not None else MAX_NUM_RESULTS
    if not isinstance(n, int):
        raise ValueError("num_results must be an integer.")
    if n < 1:
        return 1
    if n > ceiling:
        return ceiling
    return n


def validate_style(s: str) -> str:
    allowed = {"executive", "bullets", "tweet"}
    if s not in allowed:
        raise ValueError(f"Style must be one of {allowed}, got {s!r}.")
    return s
