"""Importing relevan.integrations.langchain without langchain-core installed
must raise a clear ImportError telling the user what to install."""

from __future__ import annotations

import importlib
import sys


def test_missing_langchain_core_gives_clear_error(monkeypatch: "pytest.MonkeyPatch") -> None:
    import pytest  # local import so the type hint in the signature works

    # Remove any already-imported langchain_core modules from sys.modules,
    # then block the import by injecting None as a sentinel.
    for key in list(sys.modules):
        if key == "langchain_core" or key.startswith("langchain_core."):
            monkeypatch.delitem(sys.modules, key)
    # Also unload the integration itself so its cached import state is gone.
    for key in list(sys.modules):
        if key.startswith("relevan.integrations.langchain"):
            monkeypatch.delitem(sys.modules, key)

    monkeypatch.setitem(sys.modules, "langchain_core", None)  # type: ignore[arg-type]
    monkeypatch.setitem(sys.modules, "langchain_core.documents", None)  # type: ignore[arg-type]

    with pytest.raises(ImportError, match='pip install "relevan\\[langchain\\]"'):
        importlib.import_module("relevan.integrations.langchain")
