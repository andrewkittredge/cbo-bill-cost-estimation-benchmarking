from collections.abc import Sequence
from typing import Any

from deepagents import create_deep_agent
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_core.tools import StructuredTool

from agent.subagents.page_reader.page_answer import PageAnswer
from agent.subagents.page_reader.page_reader_sub_agent import page_reader_sub_agent
from agent.subagents.page_reader.passage import Passage
from agent.subagents.page_reader.read_in_parts import PART_CHARS
from tests.fake_chat_model import FakeChatModel

QUESTION = "https://example.gov/budget: the appropriation for samples."

DECLINED = "A garbled table."
"""A line that has the model decline the text it is in."""


class PageReaderModel(FakeChatModel):
    """Stands in for the page reader's Claude: fetches the page, then answers from the text it is given.

    The parts of a page are read side by side, so its answers go by what it is
    sent and not by the order of the requests.
    """

    settings: list[dict[str, Any]]
    """The settings of each request, beside the tools."""

    def bind_tools(self, tools: Sequence[Any], **kwargs: Any) -> "PageReaderModel":
        """Keep the settings the agent asks for."""
        self.settings.append(kwargs)
        return self

    def _generate(self, messages: list[BaseMessage], *args: Any, **kwargs: Any) -> ChatResult:
        self.requests.append(messages)
        last = messages[-1]
        if isinstance(last, ToolMessage) and DECLINED in last.text:
            refusal = {"stop_reason": "refusal", "model_provider": "anthropic"}
            message = AIMessage("", response_metadata=refusal)
        elif isinstance(last, ToolMessage):
            first_line = last.text.splitlines()[0]
            line = last.text.splitlines()[-1]
            passage = Passage(text=line, context="", values=[])
            answer = PageAnswer(covers=first_line, passages=[passage], links=[])
            message = AIMessage(answer.model_dump_json())
        else:
            call = {"name": "fetch", "args": {"url": "https://example.gov/budget"}, "id": "call_1"}
            message = AIMessage("", tool_calls=[call])
        generation = ChatGeneration(message=message)
        return ChatResult(generations=[generation])


def read_page(text: str) -> tuple[PageAnswer, PageReaderModel]:
    """Have the page reader read a page of this text: its answer, and the model it ran on."""

    def fetch(url: str) -> str:
        """Fetch a page."""
        return text

    model = PageReaderModel(responses=[], requests=[], settings=[])
    tool = StructuredTool.from_function(fetch)
    spec: Any = page_reader_sub_agent(model, tool, [])
    agent = create_deep_agent(
        model=model,
        tools=spec["tools"],
        system_prompt=spec["system_prompt"],
        middleware=spec["middleware"],
        response_format=spec["response_format"],
    )
    question = HumanMessage(QUESTION)
    state = agent.invoke({"messages": [question]})
    return state["structured_response"], model


def test_a_long_page_is_read_in_parts_and_the_answers_joined_in_order():
    """No request holds more than a part, every line is in one, and no passage is lost."""
    lines = [f"Line {number} of the budget." for number in range(16_000)]
    page = "\n".join(lines)
    answer, model = read_page(page)
    _, *readings = model.requests
    shown = [request[-1].text for request in readings]
    assert len(shown) == 3
    assert all(len(text) < PART_CHARS + 100 for text in shown)
    read = {line for text in shown for line in text.splitlines()}
    assert set(lines) <= read
    assert answer.covers == " ".join(f"Part {number} of 3 of the page:" for number in (1, 2, 3))
    assert len(answer.passages) == 3
    assert answer.passages[-1].text == lines[-1]


def test_a_part_is_answered_and_the_page_not_fetched_again():
    """Claude may call no tool in the requests for the parts, and may in the one before them."""
    page = "A line of the budget.\n" * 10_000
    _, model = read_page(page)
    fetching, *readings = model.settings
    assert "tool_choice" not in fetching
    assert [settings["tool_choice"] for settings in readings] == [{"type": "none"}] * 2


def test_a_page_no_longer_than_a_part_is_read_whole():
    """The request holds the page as it was fetched."""
    page = "A line of the budget.\n" * 5_000
    _, model = read_page(page)
    _, reading = model.requests
    assert reading[-1].text == page


def test_a_part_claude_declines_is_left_out_and_the_rest_answered():
    """The answer says which part was not read, and has what the others gave."""
    page = "A line of the budget.\n" * 10_000 + DECLINED
    answer, _ = read_page(page)
    assert answer.covers == "Part 1 of 2 of the page: Part 2 of 2 could not be read."
    assert len(answer.passages) == 1
