"""Regression tests for the fuzzyShortQuery fallback shape.

Before the fix, any search response with searchContext.fallback.kind ==
"fuzzyShortQuery" raised ValueError (unknown enum member) and any fallback
without originalMinimumShouldMatch raised KeyError in from_dict.

Both cases are tested here using respx-stubbed HTTP so no live key is needed.
"""

import httpx
import respx

from relevan import AsyncClient, Client
from relevan._generated.models.search_context_fallback import SearchContextFallback
from relevan._generated.models.search_context_fallback_kind import SearchContextFallbackKind

BASE_URL = "https://api.dev.relevan.dev"


# ---------------------------------------------------------------------------
# Fixture helpers
# ---------------------------------------------------------------------------


def _base_context(**extra: object) -> dict:
    """Minimal searchContext dict; caller merges in a fallback."""
    ctx: dict = {
        "queryUsed": "cors",
        "totalHits": 2,
        "matchedTerms": ["cors"],
        "topContributingFields": ["title"],
        "titleField": "title",
        "scoringSummary": "1 field matched",
        "suggestions": "",
        "searchableFields": ["title", "body"],
        "sessionId": "session-fuzzy-1",
        "queryId": "query-fuzzy-1",
    }
    ctx.update(extra)
    return ctx


def _base_result() -> list:
    return [
        {
            "id": "doc-1",
            "score": 7.2,
            "document": {"title": "CORS in FastAPI"},
            "explanation": '"cors" matched title (7.2).',
            "matchedFields": ["title"],
            "matchedTerms": ["cors"],
        }
    ]


def _fuzzy_fallback_body() -> dict:
    """
    Real shape captured from the Relevan API (fastapi-docs index, query "cors").
    The server returns kind="fuzzyShortQuery" and fuzziness="AUTO:3,8";
    originalMinimumShouldMatch is absent.
    """
    return {
        "results": _base_result(),
        "searchContext": _base_context(
            fallback={
                "kind": "fuzzyShortQuery",
                "fuzziness": "AUTO:3,8",
            }
        ),
        "took": 5,
    }


def _relaxed_fallback_body() -> dict:
    """Existing relaxedMinimumShouldMatch shape — must still parse correctly."""
    return {
        "results": _base_result(),
        "searchContext": _base_context(
            fallback={
                "kind": "relaxedMinimumShouldMatch",
                "originalMinimumShouldMatch": "60%",
                "minimumShouldMatch": "1",
            }
        ),
        "took": 4,
    }


# ---------------------------------------------------------------------------
# Unit tests: model parsing only (no HTTP)
# ---------------------------------------------------------------------------


def test_fuzzy_fallback_kind_in_enum() -> None:
    assert SearchContextFallbackKind("fuzzyShortQuery") is SearchContextFallbackKind.FUZZYSHORTQUERY


def test_fuzzy_fallback_from_dict_parses_without_error() -> None:
    fb = SearchContextFallback.from_dict({"kind": "fuzzyShortQuery", "fuzziness": "AUTO:3,8"})
    assert fb.kind is SearchContextFallbackKind.FUZZYSHORTQUERY
    assert fb.fuzziness == "AUTO:3,8"


def test_fuzzy_fallback_missing_original_minimum_should_match() -> None:
    """fuzzyShortQuery never has originalMinimumShouldMatch — must not raise."""
    from relevan._generated.types import UNSET

    fb = SearchContextFallback.from_dict({"kind": "fuzzyShortQuery", "fuzziness": 2})
    assert fb.original_minimum_should_match is UNSET
    assert fb.minimum_should_match is UNSET
    assert fb.fuzziness == 2


def test_relaxed_fallback_still_parses() -> None:
    fb = SearchContextFallback.from_dict(
        {
            "kind": "relaxedMinimumShouldMatch",
            "originalMinimumShouldMatch": "60%",
            "minimumShouldMatch": "1",
        }
    )
    assert fb.kind is SearchContextFallbackKind.RELAXEDMINIMUMSHOULDMATCH
    assert fb.original_minimum_should_match == "60%"
    assert fb.minimum_should_match == "1"


# ---------------------------------------------------------------------------
# Integration tests: full search response round-trip via respx
# ---------------------------------------------------------------------------


@respx.mock
def test_search_with_fuzzy_fallback_returns_results() -> None:
    """A search response with kind=fuzzyShortQuery must not raise."""
    respx.post(f"{BASE_URL}/v1/org-1/indexes/fastapi-docs/search").mock(
        return_value=httpx.Response(200, json=_fuzzy_fallback_body())
    )
    client = Client(api_key="relevan_test", base_url=BASE_URL)

    result = client.search.search("org-1", "fastapi-docs", query="cors")

    assert result.results[0].id == "doc-1"
    assert result.search_context.fallback is not None
    from relevan._generated.types import UNSET

    assert result.search_context.fallback is not UNSET
    fb = result.search_context.fallback
    assert fb.kind is SearchContextFallbackKind.FUZZYSHORTQUERY
    assert fb.fuzziness == "AUTO:3,8"


@respx.mock
def test_search_with_relaxed_fallback_returns_results() -> None:
    """The existing relaxedMinimumShouldMatch shape must still work after the fix."""
    respx.post(f"{BASE_URL}/v1/org-1/indexes/fastapi-docs/search").mock(
        return_value=httpx.Response(200, json=_relaxed_fallback_body())
    )
    client = Client(api_key="relevan_test", base_url=BASE_URL)

    result = client.search.search("org-1", "fastapi-docs", query="cors middleware setup")

    assert result.results[0].id == "doc-1"
    from relevan._generated.types import UNSET

    assert result.search_context.fallback is not UNSET
    fb = result.search_context.fallback
    assert fb.kind is SearchContextFallbackKind.RELAXEDMINIMUMSHOULDMATCH
    assert fb.original_minimum_should_match == "60%"


@respx.mock
async def test_async_search_with_fuzzy_fallback() -> None:
    respx.post(f"{BASE_URL}/v1/org-1/indexes/fastapi-docs/search").mock(
        return_value=httpx.Response(200, json=_fuzzy_fallback_body())
    )
    async with AsyncClient(api_key="relevan_test", base_url=BASE_URL) as client:
        result = await client.search.search("org-1", "fastapi-docs", query="cors")

    assert result.results[0].id == "doc-1"
    from relevan._generated.types import UNSET

    fb = result.search_context.fallback
    assert fb is not UNSET
    assert fb.kind is SearchContextFallbackKind.FUZZYSHORTQUERY  # type: ignore[union-attr]
