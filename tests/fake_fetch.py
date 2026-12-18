from dataclasses import dataclass
from typing import Any

from langchain.agents.middleware import ToolCallRequest
from langchain_core.messages import ToolMessage

from web_fetch.fetched_page import FetchedPage


@dataclass
class FakeFetch:
    """Stands in for a tool, as a middleware's handler: gives every call one answer, and keeps the calls' arguments."""

    text: str
    """What Claude is told: a page's text, or why the fetch failed."""

    fetched: FetchedPage | None
    """What goes with the answer of a fetch that brought a page. None for a
    fetch that failed, or another tool's answer."""

    asked: list[dict[str, Any]]
    """The arguments of each call, in the order they were made."""

    def __call__(self, request: ToolCallRequest) -> ToolMessage:
        """Answer a tool call the way the tool does."""
        call = request.tool_call
        self.asked.append(call["args"])
        return ToolMessage(self.text, artifact=self.fetched, tool_call_id=call["id"], name=call["name"])
