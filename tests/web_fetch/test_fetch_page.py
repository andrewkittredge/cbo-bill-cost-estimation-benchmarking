import io
from dataclasses import dataclass
from typing import Any

import pytest
import requests
from langchain_core.messages import AIMessage, ToolCall, ToolMessage
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode

from web_fetch import fetch_page as module
from web_fetch.fetch_page import fetch_page
from web_fetch.fetched_page import FetchedPage

URL = "https://example.com/article"
HTML = b"<html><head><title>Veterans</title></head><body><p>54,000 veterans are affected.</p></body></html>"


@dataclass
class Site:
    """Stands in for the web: answers every request with one page, and keeps the URLs asked for."""

    status: int

    ended_at: str
    """Where the request ended, after any redirect."""

    asked: list[str]

    def __call__(self, url: str, **kwargs: Any) -> requests.Response:
        """Answer a request the way `SESSION.get` does."""
        self.asked.append(url)
        response = requests.Response()
        response.status_code = self.status
        response.url = self.ended_at
        response.headers["Content-Type"] = "text/html; charset=utf-8"
        response.raw = io.BytesIO(HTML)
        return response


def fetched(monkeypatch: pytest.MonkeyPatch, site: Site) -> ToolMessage:
    """Have the tool fetch URL from this site: its answer to the call."""
    monkeypatch.setattr(module.SESSION, "get", site)
    call = ToolCall(name="fetch_page", args={"url": URL}, id="call_1", type="tool_call")
    return fetch_page.invoke(call)


def test_a_page_is_returned_as_text_with_its_title(monkeypatch: pytest.MonkeyPatch):
    """Claude gets the page's text as Markdown, and what goes with it says where it is from."""
    site = Site(200, URL, [])
    answer = fetched(monkeypatch, site)
    assert "54,000 veterans are affected." in answer.content
    assert answer.artifact == FetchedPage(URL, "Veterans")
    assert site.asked == [URL]


def test_a_redirect_is_told_by_where_the_request_ended(monkeypatch: pytest.MonkeyPatch):
    """The page's address is the one the site led to, not the one asked for."""
    site = Site(200, "https://example.org/moved", [])
    answer = fetched(monkeypatch, site)
    assert answer.artifact == FetchedPage("https://example.org/moved", "Veterans")


def test_a_failed_request_is_reported_to_claude(monkeypatch: pytest.MonkeyPatch):
    """A site's error is the tool's answer, not an exception, and no page goes with it."""
    site = Site(404, URL, [])
    answer = fetched(monkeypatch, site)
    assert answer.content.startswith("The fetch failed: 404")
    assert answer.artifact is None


def test_a_call_without_a_url_is_answered_with_an_error():
    """Claude is told its call has no URL, and the run goes on."""
    tools = ToolNode([fetch_page])
    builder = StateGraph(MessagesState)
    builder.add_node("tools", tools)
    builder.add_edge(START, "tools")
    graph = builder.compile()
    call = ToolCall(name="fetch_page", args={}, id="call_1", type="tool_call")
    message = AIMessage("", tool_calls=[call])

    state = graph.invoke({"messages": [message]})

    answer = state["messages"][-1]
    assert answer.status == "error"
    assert "url: Field required" in answer.content
