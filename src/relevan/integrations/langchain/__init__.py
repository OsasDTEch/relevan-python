"""LangChain integration for Relevan search.

A `BaseRetriever` over Relevan search with the feedback loop built in.
Install with `pip install relevan[langchain]`.
"""

from relevan.integrations.langchain.retriever import RelevanRetriever

__version__ = "0.1.0"
__all__ = ["RelevanRetriever", "__version__"]
