from typing import Any

from langchain_core.tools import StructuredTool

from agent.tools.search_tools import search_tools


def read(url: str) -> str:
    """Stands in for a caller's own fetch."""
    return url


def api_tools(searches: int, blocked_domains: tuple[str, ...]) -> list[dict[str, Any]]:
    """The tools when the caller gives no fetch tool: both the API's, as dicts."""
    tools = search_tools(searches, blocked_domains)
    return [tool for tool in tools if isinstance(tool, dict)]


def test_blocks_the_domains_in_both_tools():
    """Search and fetch both refuse the blocked sites."""
    search, fetch = api_tools(6, ("cbo.gov",))
    assert search.get("blocked_domains") == ["cbo.gov"]
    assert fetch.get("blocked_domains") == ["cbo.gov"]
    assert search.get("max_uses") == 6


def test_blocks_nothing_without_domains():
    """With no domains the tools carry no block."""
    search, fetch = api_tools(4, ())
    assert search.get("blocked_domains") is None
    assert fetch.get("blocked_domains") is None


def test_a_caller_s_fetch_tool_replaces_the_api_s():
    """The search stays the API's; the fetch is the tool given."""
    own = StructuredTool.from_function(read, name="web_fetch", description="Fetch a page.")
    search, fetch = search_tools(4, ("cbo.gov",), own)
    assert isinstance(search, dict)
    assert search["name"] == "web_search"
    assert fetch is own
