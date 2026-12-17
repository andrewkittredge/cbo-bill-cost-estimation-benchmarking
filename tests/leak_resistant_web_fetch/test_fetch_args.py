from langchain_core.messages import AIMessage
from langchain_core.tools import StructuredTool
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode

from leak_resistant_web_fetch.fetch_args import FetchArgs
from leak_resistant_web_fetch.fetch_page import TOOL_DESCRIPTION, TOOL_NAME, FetchPage
from tests.fake_chat_model import FakeChatModel


def test_a_call_without_a_url_is_answered_with_an_error():
    """Claude is told its call has no URL, and the run goes on."""
    judge = FakeChatModel(responses=[], requests=[])
    fetch = FetchPage("H.R. 1, Sample Act", ["cbo.gov"], judge)
    tool = StructuredTool.from_function(
        func=fetch, name=TOOL_NAME, description=TOOL_DESCRIPTION, args_schema=FetchArgs
    )
    tools = ToolNode([tool])
    builder = StateGraph(MessagesState)
    builder.add_node("tools", tools)
    builder.add_edge(START, "tools")
    graph = builder.compile()
    call = {"name": TOOL_NAME, "args": {}, "id": "call_1", "type": "tool_call"}
    message = AIMessage("", tool_calls=[call])

    state = graph.invoke({"messages": [message]})

    answer = state["messages"][-1]
    assert answer.status == "error"
    assert "url: Field required" in answer.content
