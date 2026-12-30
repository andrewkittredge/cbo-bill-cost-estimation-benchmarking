import io
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from functools import partial
from typing import Any

import pytest
import requests
from langchain_core.messages import AIMessage, ToolCall, ToolMessage
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode

from web_fetch import page_markdown as module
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


def test_a_failed_request_raises(monkeypatch: pytest.MonkeyPatch):
    """A site's error is raised, not answered: the middleware around the tool tells Claude of it."""
    site = Site(404, URL, [])
    with pytest.raises(requests.HTTPError, match="404"):
        fetched(monkeypatch, site)


def test_a_page_fetched_again_is_not_requested_again(monkeypatch: pytest.MonkeyPatch):
    """The second call is answered with what the first kept: the site is asked once."""
    site = Site(200, URL, [])
    first = fetched(monkeypatch, site)
    second = fetched(monkeypatch, site)
    assert second.content == first.content
    assert second.artifact == first.artifact
    assert site.asked == [URL]


def test_what_is_kept_of_a_page_is_plain_text(monkeypatch: pytest.MonkeyPatch):
    """The title markitdown gives of an HTML page holds the whole parsed page, which is not to be kept with it."""
    site = Site(200, URL, [])
    answer = fetched(monkeypatch, site)
    assert type(answer.content) is str
    assert type(answer.artifact.title) is str


def test_a_failed_request_is_not_kept(monkeypatch: pytest.MonkeyPatch):
    """A URL a site refused is requested again the next time it is asked for."""
    down = Site(404, URL, [])
    with pytest.raises(requests.HTTPError, match="404"):
        fetched(monkeypatch, down)
    up = Site(200, URL, [])
    answer = fetched(monkeypatch, up)
    assert "54,000 veterans are affected." in answer.content
    assert up.asked == [URL]


def slow_get(site: Site, url: str, **kwargs: Any) -> requests.Response:
    """Answer a request as `site` does, after a while: long enough for another call to start."""
    time.sleep(0.3)
    return site(url, **kwargs)


def test_calls_for_one_url_at_the_same_time_fetch_it_once(monkeypatch: pytest.MonkeyPatch):
    """The second call waits for the first, and is answered with what it kept."""
    site = Site(200, URL, [])
    get = partial(slow_get, site)
    monkeypatch.setattr(module.SESSION, "get", get)
    call = ToolCall(name="fetch_page", args={"url": URL}, id="call_1", type="tool_call")
    with ThreadPoolExecutor(2) as pool:
        first = pool.submit(fetch_page.invoke, call)
        second = pool.submit(fetch_page.invoke, call)
    assert first.result().content == second.result().content
    assert site.asked == [URL]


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
