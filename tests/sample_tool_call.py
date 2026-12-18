from typing import Any
from unittest.mock import Mock

from langchain.agents.middleware import ToolCallRequest
from langchain_core.messages import ToolCall
from langgraph.prebuilt import ToolRuntime

from leak_resistant_web_fetch.leak_guard import LeakGuard


def sample_tool_call(name: str, args: dict[str, Any], guard: LeakGuard) -> ToolCallRequest:
    """A tool call as a middleware is handed it, in a run whose context is this guard."""
    call = ToolCall(name=name, args=args, id="call_1", type="tool_call")
    writer = Mock()
    runtime = ToolRuntime(state={}, context=guard, config={}, stream_writer=writer, tool_call_id="call_1", store=None)
    return ToolCallRequest(tool_call=call, tool=None, state={}, runtime=runtime)
