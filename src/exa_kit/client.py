"""Core Exa API client wrapper."""

from exa_py import Exa

from exa_kit.config import (
    get_api_key,
    DEFAULT_NUM_RESULTS,
    DEFAULT_HIGHLIGHTS_CHARS,
)
from exa_kit.cost import estimate_cost, add_to_session, log_request
from exa_kit.validators import validate_query, validate_urls, validate_num_results

_client: Exa | None = None


class ExaKitError(Exception):
    """Raised when an Exa API call fails."""


def _get_client() -> Exa:
    global _client
    if _client is None:
        _client = Exa(api_key=get_api_key())
    return _client


def _extract_cost(response) -> dict:
    """Extract cost info from SDK response if available."""
    if hasattr(response, "cost_dollars") and response.cost_dollars is not None:
        cd = response.cost_dollars
        return {"total": cd.total if hasattr(cd, "total") else 0.0}
    return {}


def search_highlights(
    query,
    *,
    num_results=DEFAULT_NUM_RESULTS,
    use_autoprompt=True,
    type="auto",
    category=None,
    start_published_date=None,
    highlights_chars=DEFAULT_HIGHLIGHTS_CHARS,
    **extra,
) -> dict:
    query = validate_query(query)
    num_results = validate_num_results(num_results)

    cost_est = estimate_cost("search", num_results)

    try:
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
    except Exception as e:
        raise ExaKitError(f"search_highlights failed: {e}") from e

    sdk_cost = _extract_cost(resp)
    actual_cost = sdk_cost.get("total", cost_est)
    add_to_session(actual_cost)
    log_request("search", num_results, actual_cost)

    results = []
    for r in resp.results:
        results.append({
            "title": r.title,
            "url": r.url,
            "highlights": r.highlights or [],
            "score": r.score,
        })

    return {
        "results": results,
        "cost": {"estimated": cost_est, **sdk_cost},
        "request_id": None,
    }


def get_contents(urls, *, text_max_chars=3000, **extra) -> dict:
    urls = validate_urls(urls)
    urls = urls[:3]  # cap to 3 by default to save credits

    cost_est = estimate_cost("contents", len(urls))

    try:
        resp = _get_client().get_contents(
            urls,
            text={"max_characters": text_max_chars},
            **extra,
        )
    except Exception as e:
        raise ExaKitError(f"get_contents failed: {e}") from e

    sdk_cost = _extract_cost(resp)
    actual_cost = sdk_cost.get("total", cost_est)
    add_to_session(actual_cost)
    log_request("contents", len(urls), actual_cost)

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


def find_similar(url, *, num_results=DEFAULT_NUM_RESULTS, highlights_chars=DEFAULT_HIGHLIGHTS_CHARS, **extra) -> dict:
    num_results = validate_num_results(num_results)
    cost_est = estimate_cost("find_similar", num_results)

    try:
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
    except Exception as e:
        raise ExaKitError(f"find_similar failed: {e}") from e

    sdk_cost = _extract_cost(resp)
    actual_cost = sdk_cost.get("total", cost_est)
    add_to_session(actual_cost)
    log_request("find_similar", num_results, actual_cost)

    results = []
    for r in resp.results:
        results.append({
            "title": r.title,
            "url": r.url,
            "highlights": r.highlights or [],
            "score": r.score,
        })

    return {
        "results": results,
        "cost": {"estimated": cost_est, **sdk_cost},
        "request_id": None,
    }


def answer_with_citations(query, *, num_results=5, **extra) -> dict:
    query = validate_query(query)
    num_results = validate_num_results(num_results)
    cost_est = estimate_cost("answer", num_results)

    try:
        resp = _get_client().answer(query, **extra)
    except Exception as e:
        raise ExaKitError(f"answer_with_citations failed: {e}") from e

    sdk_cost = _extract_cost(resp) if hasattr(resp, "cost_dollars") else {}
    actual_cost = sdk_cost.get("total", cost_est)
    add_to_session(actual_cost)
    log_request("answer", num_results, actual_cost)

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
