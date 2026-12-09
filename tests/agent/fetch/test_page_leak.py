from unittest.mock import Mock

import pytest
from langchain_core.messages import AIMessage

from agent.fetch import page_leak as module
from agent.fetch.leak import Leak
from agent.fetch.page_leak import page_leak
from tests.fake_chat_model import FakeChatModel

QUESTION = "How much would H.R. 1 change direct spending?"
URL = "https://example.com/article"


def test_claude_is_sent_the_question_and_the_page_and_its_verdict_returned(
    monkeypatch: pytest.MonkeyPatch,
):
    """The request holds the question, the URL and the page's text."""
    verdict = {"reason": "It quotes CBO's figure.", "reports_estimate": True}
    call = {"name": "Leak", "args": verdict, "id": "call_1"}
    reply = AIMessage("", tool_calls=[call])
    model = FakeChatModel(responses=[reply], requests=[])
    fake = Mock(return_value=model)
    monkeypatch.setattr(module, "judge_model", fake)
    leak = page_leak(QUESTION, URL, "CBO says $5 million.")
    assert leak == Leak(reason="It quotes CBO's figure.", reports_estimate=True)
    (request,) = model.requests
    prompt = request[-1].text
    assert QUESTION in prompt
    assert URL in prompt
    assert "CBO says $5 million." in prompt
