"""Shared fixtures for the LangChain integration tests."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
def recorded_search() -> Any:
    """Real Relevan response for 'turquoise velvet chair' on wands-bench, size 3.

    Recorded 30 Nov 2026 with relevan SDK 0.2.1, parsed by the SDK's own model.
    """
    from relevan._generated.models.search_result import SearchResult

    data = json.loads(
        (FIXTURES / "search_wands_turquoise_velvet_chair.json").read_text("utf-8")
    )
    return SearchResult.from_dict(data)
