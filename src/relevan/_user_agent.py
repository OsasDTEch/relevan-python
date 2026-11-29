from __future__ import annotations

from importlib.metadata import version


def resolve_user_agent(user_agent: str | None) -> str:
    """Resolve the `User-Agent` header that every request sends.

    The firewall of the API refuses a request with no `User-Agent` and no
    credential. This client always sends both, so the header names the client.

    Args:
        user_agent: The value to send, or `None` for this client's own name and
            version.

    Returns:
        The value to send: the argument, else `relevan-python/<this package's version>`.
    """
    return user_agent if user_agent is not None else f"relevan-python/{version('relevan')}"
