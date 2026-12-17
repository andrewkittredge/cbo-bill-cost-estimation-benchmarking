from typing import Any

from langchain_core.messages import AIMessage, BaseMessage
from langchain_core.outputs import ChatGeneration, ChatResult

from leak_resistant_web_fetch.leak import Leak
from leak_resistant_web_fetch.page_leak import PART_CHARS, page_leak
from tests.fake_chat_model import FakeChatModel

BILL = "H.R. 1, Sample Act"
URL = "https://example.com/article"
ESTIMATE = "CBO says $5 million."


class JudgeModel(FakeChatModel):
    """Stands in for the judge: finds a leak in a text that has ESTIMATE in it, whatever the order it is asked in."""

    def _generate(self, messages: list[BaseMessage], *args: Any, **kwargs: Any) -> ChatResult:
        self.requests.append(messages)
        leaks = ESTIMATE in messages[-1].text
        verdict = {"reason": "A reason.", "reports_estimate": leaks}
        call = {"name": "Leak", "args": verdict, "id": "call_1"}
        message = AIMessage("", tool_calls=[call])
        generation = ChatGeneration(message=message)
        return ChatResult(generations=[generation])


def test_claude_is_sent_the_bill_and_the_page_and_its_verdict_returned():
    """The request holds the bill, the URL and the page's text."""
    verdict = {"reason": "It quotes CBO's figure.", "reports_estimate": True}
    call = {"name": "Leak", "args": verdict, "id": "call_1"}
    reply = AIMessage("", tool_calls=[call])
    model = FakeChatModel(responses=[reply], requests=[])
    leak = page_leak(model, BILL, URL, "CBO says $5 million.")
    assert leak == Leak(reason="It quotes CBO's figure.", reports_estimate=True)
    (request,) = model.requests
    prompt = request[-1].text
    assert BILL in prompt
    assert URL in prompt
    assert "CBO says $5 million." in prompt


def test_a_long_page_is_judged_in_parts_to_its_end():
    """An estimate in the last line is found, and no request holds more than a part."""
    page = "A line of the report.\n" * 15_000 + ESTIMATE
    model = JudgeModel(responses=[], requests=[])
    leak = page_leak(model, BILL, URL, page)
    assert leak.reports_estimate
    assert len(model.requests) == 3
    assert all(len(request[-1].text) < PART_CHARS + 1_000 for request in model.requests)


def test_a_long_page_without_the_estimate_passes():
    """Every part is judged, and none withholds the page."""
    page = "A line of the report.\n" * 15_000
    model = JudgeModel(responses=[], requests=[])
    leak = page_leak(model, BILL, URL, page)
    assert not leak.reports_estimate
    assert len(model.requests) == 3


def test_a_page_with_no_text_is_judged():
    """The splitter makes no part of it, and it is sent all the same."""
    model = JudgeModel(responses=[], requests=[])
    leak = page_leak(model, BILL, URL, "")
    assert not leak.reports_estimate
    assert len(model.requests) == 1
