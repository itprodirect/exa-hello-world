"""Core Exa API client wrapper with retry and caching."""

import sys
import time
from functools import wraps

from exa_py import Exa

from exa_kit.cache import cached_call
from exa_kit.config import (
    get_api_key,
    DEFAULT_NUM_RESULTS,
    DEFAULT_HIGHLIGHTS_CHARS,
)
from exa_kit.cost import estimate_cost, add_to_session, log_request
from exa_kit.validators import validate_query, validate_urls, validate_num_results

_client: Exa | None = None

_RETRY_MAX = 3
_RETRY_BACKOFF = [1.0, 2.0, 4.0]
_RETRYABLE_STATUSES = {429, 500, 502, 503, 504}


class ExaKitError(Exception):
    """Raised when an Exa API call fails."""


def _get_client() -> Exa:
    global _client
    if _client is None:
        _client = Exa(api_key=get_api_key())
    return _client


def _is_retryable(exc: Exception) -> bool:
    if isinstance(exc, (ConnectionError, TimeoutError)):
        return True
    try:
        import httpx
        if isinstance(exc, httpx.HTTPStatusError):
            return exc.response.status_code in _RETRYABLE_STATUSES
    except ImportError:
        pass
    return False


def _retry(method_name: str):
    """Decorator that retries on transient failures with exponential backoff."""
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            last_exc = None
            for attempt in range(1, _RETRY_MAX + 1):
                try:
                    return fn(*args, **kwargs)
                except Exception as e:
                    last_exc = e
                    if not _is_retryable(e) or attempt == _RETRY_MAX:
                        break
                    delay = _RETRY_BACKOFF[attempt - 1]
                    print(
                        f"[exa-kit] RETRY method={method_name} "
                        f"attempt={attempt + 1}/{_RETRY_MAX} "
                        f"after={delay:.1f}s reason={type(e).__name__}",
                        file=sys.stderr,
                    )
                    time.sleep(delay)
            raise ExaKitError(
                f"{method_name} failed after {attempt} attempt(s): {last_exc}"
            ) from last_exc
        return wrapper
    return decorator


def _extract_cost(response) -> dict:
    """Extract cost info from SDK response if available."""
    if hasattr(response, "cost_dollars") and response.cost_dollars is not None:
        cd = response.cost_dollars
        return {"total": cd.total if hasattr(cd, "total") else 0.0}
    return {}


def _format_results_highlights(resp) -> list[dict]:
    results = []
    for r in resp.results:
        results.append({
            "title": r.title,
            "url": r.url,
            "highlights": r.highlights or [],
            "score": r.score,
        })
    return results


def search_highlights(
    query,
    *,
    num_results=DEFAULT_NUM_RESULTS,
    use_autoprompt=True,
    type="auto",
    category=None,
    start_published_date=None,
    highlights_chars=DEFAULT_HIGHLIGHTS_CHARS,
    use_cache=True,
    **extra,
) -> dict:
    query = validate_query(query)
    num_results = validate_num_results(num_results)
    cost_est = estimate_cost("search", num_results)

    cache_opts = {
        "num_results": num_results,
        "type": type,
        "category": category,
        "start_published_date": start_published_date,
    }

    @_retry("search")
    def _call():
        resp = _get_client().search(
            query,
            num_results=num_results,
            type=type,
            category=category,
            start_published_date=start_published_date,
            contents={
                "highlights": {
                    "num_sentences": 3,
                    "highlights_per_url": 1,
                },
            },
            **extra,
        )
        sdk_cost = _extract_cost(resp)
        return {
            "results": _format_results_highlights(resp),
            "cost": {"estimated": cost_est, **sdk_cost},
            "request_id": None,
        }

    if use_cache:
        result, was_cached = cached_call("search", query, cache_opts, _call)
    else:
        result = _call()
        was_cached = False

    if not was_cached:
        actual_cost = result["cost"].get("total", cost_est)
        add_to_session(actual_cost)
        log_request("search", num_results, actual_cost)

    return result


def get_contents(urls, *, text_max_chars=3000, use_cache=True, **extra) -> dict:
    urls = validate_urls(urls)
    urls = urls[:3]  # cap to 3 by default to save credits
    cost_est = estimate_cost("contents", len(urls))

    cache_opts = {"text_max_chars": text_max_chars, "urls": urls}

    @_retry("contents")
    def _call():
        resp = _get_client().get_contents(
            urls,
            text={"max_characters": text_max_chars},
            **extra,
        )
        sdk_cost = _extract_cost(resp)
        results = []
        for r in resp.results:
            results.append({
                "url": r.url,
                "title": r.title,
                "text": r.text or "",
            })
        return {
            "results": results,
            "cost": {"estimated": cost_est, **sdk_cost},
        }

    if use_cache:
        result, was_cached = cached_call("contents", str(urls), cache_opts, _call)
    else:
        result = _call()
        was_cached = False

    if not was_cached:
        actual_cost = result["cost"].get("total", cost_est)
        add_to_session(actual_cost)
        log_request("contents", len(urls), actual_cost)

    return result


def find_similar(url, *, num_results=DEFAULT_NUM_RESULTS, highlights_chars=DEFAULT_HIGHLIGHTS_CHARS, use_cache=True, **extra) -> dict:
    num_results = validate_num_results(num_results)
    cost_est = estimate_cost("find_similar", num_results)

    cache_opts = {"num_results": num_results}

    @_retry("find_similar")
    def _call():
        resp = _get_client().find_similar(
            url,
            num_results=num_results,
            contents={
                "highlights": {
                    "num_sentences": 3,
                    "highlights_per_url": 1,
                },
            },
            **extra,
        )
        sdk_cost = _extract_cost(resp)
        return {
            "results": _format_results_highlights(resp),
            "cost": {"estimated": cost_est, **sdk_cost},
            "request_id": None,
        }

    if use_cache:
        result, was_cached = cached_call("find_similar", url, cache_opts, _call)
    else:
        result = _call()
        was_cached = False

    if not was_cached:
        actual_cost = result["cost"].get("total", cost_est)
        add_to_session(actual_cost)
        log_request("find_similar", num_results, actual_cost)

    return result


def answer_with_citations(query, *, num_results=5, use_cache=True, **extra) -> dict:
    query = validate_query(query)
    num_results = validate_num_results(num_results)
    cost_est = estimate_cost("answer", num_results)

    cache_opts = {"num_results": num_results}

    @_retry("answer")
    def _call():
        resp = _get_client().answer(query, **extra)
        sdk_cost = _extract_cost(resp) if hasattr(resp, "cost_dollars") else {}

        citations = []
        if hasattr(resp, "citations") and resp.citations:
            for c in resp.citations:
                citations.append({
                    "title": getattr(c, "title", None),
                    "url": getattr(c, "url", ""),
                    "highlight": getattr(c, "text", ""),
                })

        return {
            "answer": resp.answer if hasattr(resp, "answer") else str(resp),
            "citations": citations,
            "cost": {"estimated": cost_est, **sdk_cost},
        }

    if use_cache:
        result, was_cached = cached_call("answer", query, cache_opts, _call)
    else:
        result = _call()
        was_cached = False

    if not was_cached:
        actual_cost = result["cost"].get("total", cost_est)
        add_to_session(actual_cost)
        log_request("answer", num_results, actual_cost)

    return result
