from collections.abc import Sequence
from typing import Any

from langchain_core.tools import BaseTool


def search_tools(
    searches: int, blocked_domains: Sequence[str], fetch_tool: BaseTool | None = None
) -> list[dict[str, Any] | BaseTool]:
    """The web tools a propose or research call gives Claude.

    Args:
        searches: How many searches one API request may make.
        blocked_domains: Sites whose pages may be neither search results nor
            fetched, as domains ('example.com') or domains with a path
            ('example.com/reports'). Empty: nothing is blocked.
        fetch_tool: A tool the caller runs itself, to fetch pages with in
            place of the API's web_fetch tool: the caller then decides which
            pages Claude reads, and `blocked_domains` applies to the search
            only. None: the API's web_fetch tool.

    Returns:
        The web_search tool and the web_fetch tool.
    """
    blocked = list(blocked_domains) or None
    search: dict[str, Any] = {
        "type": "web_search_20260209",
        "name": "web_search",
        "max_uses": searches,
        "blocked_domains": blocked,
    }
    if fetch_tool is not None:
        return [search, fetch_tool]
    fetch: dict[str, Any] = {
        "type": "web_fetch_20260209",
        "name": "web_fetch",
        "max_uses": 4,
        "blocked_domains": blocked,
    }
    return [search, fetch]
