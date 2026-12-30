from unittest.mock import Mock

import pytest
import requests
from langchain.agents.middleware import ToolErrorMiddleware
from langchain_core.messages import AIMessage, ToolCall, ToolMessage
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode
from markitdown import MarkItDownException

from web_fetch import page_markdown as module
from web_fetch.fetch_failure import fetch_failure
from web_fetch.fetch_page import fetch_page

URL = "https://example.com/article"


def answered(monkeypatch: pytest.MonkeyPatch, get: Mock, convert: Mock) -> ToolMessage:
    """Have an agent's tools fetch URL, with the middleware around them: the answer to the call.

    The site is `get`, which stands in for `SESSION.get`, and `convert` for the
    converter's `convert_response`.
    """
    monkeypatch.setattr(module.SESSION, "get", get)
    monkeypatch.setattr(module.CONVERTER, "convert_response", convert)
    middleware = ToolErrorMiddleware(fetch_failure, tools=[fetch_page])
    tools = ToolNode([fetch_page], wrap_tool_call=middleware.wrap_tool_call)
    builder = StateGraph(MessagesState)
    builder.add_node("tools", tools)
    builder.add_edge(START, "tools")
    graph = builder.compile()
    call = ToolCall(name="fetch_page", args={"url": URL}, id="call_1", type="tool_call")
    message = AIMessage("", tool_calls=[call])
    state = graph.invoke({"messages": [message]})
    return state["messages"][-1]


def test_a_failed_request_is_told_to_claude_as_an_error(monkeypatch: pytest.MonkeyPatch):
    """The run goes on: the call is answered with why the request failed, marked an error."""
    refused = requests.ConnectionError("connection refused")
    get = Mock(side_effect=refused)
    convert = Mock()

    answer = answered(monkeypatch, get, convert)

    assert answer.status == "error"
    assert answer.content == "The fetch failed: connection refused"
    assert answer.tool_call_id == "call_1"


def test_a_page_that_cannot_be_converted_is_told_to_claude_as_an_error(monkeypatch: pytest.MonkeyPatch):
    """A PDF over markitdown's limits, say."""
    over = MarkItDownException("PDF total character limit exceeded")
    get = Mock()
    convert = Mock(side_effect=over)

    answer = answered(monkeypatch, get, convert)

    assert answer.status == "error"
    assert answer.content == "The page could not be read: PDF total character limit exceeded"


def test_any_other_error_ends_the_run(monkeypatch: pytest.MonkeyPatch):
    """Only a failed fetch is told to Claude: a bug in the tool is raised."""
    bug = RuntimeError("a bug")
    get = Mock()
    convert = Mock(side_effect=bug)

    with pytest.raises(RuntimeError, match="a bug"):
        answered(monkeypatch, get, convert)
