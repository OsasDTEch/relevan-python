"""LangChain integration for Relevan search.

A `BaseRetriever` over Relevan search with the feedback loop built in.
Install with `pip install "relevan[langchain]"`.
"""

try:
    from langchain_core.documents import Document as _  # noqa: F401
except ImportError as _exc:
    raise ImportError(
        "relevan.integrations.langchain requires langchain-core. "
        'Install it with: pip install "relevan[langchain]"'
    ) from _exc

from relevan.integrations.langchain.retriever import RelevanRetriever

__version__ = "0.1.0"
__all__ = ["RelevanRetriever", "__version__"]
