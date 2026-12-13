from unittest.mock import Mock

import pytest
from langchain_core.messages import AIMessage

from evals.cbo.judges.explain_deficit_difference import (
    explain_deficit_difference as module,
)
from evals.cbo.judges.explain_deficit_difference.explain_deficit_difference import (
    explain_deficit_difference,
)
from tests.fake_chat_model import FakeChatModel
from tests.sample_answer import sample_answer
from tests.sample_reference import CBO_URL, sample_reference

EXPLANATION = "CBO counted a provision the agent left out."


def fake_model(monkeypatch: pytest.MonkeyPatch) -> FakeChatModel:
    """Put a fake that answers with the explanation in place of the chat model."""
    call = {"name": "Explanation", "args": {"explanation": EXPLANATION}, "id": "call_1"}
    reply = AIMessage("", tool_calls=[call])
    model = FakeChatModel(responses=[reply], requests=[])
    fake = Mock(return_value=model)
    monkeypatch.setattr(module, "chat_model", fake)
    return model


def test_the_feedback_is_the_difference_with_claude_s_explanation(monkeypatch: pytest.MonkeyPatch):
    """Its score is the gap between the two deficits as a percentage of CBO's, its comment what Claude answered."""
    fake_model(monkeypatch)
    outputs = sample_answer()
    reference = sample_reference()
    feedback = explain_deficit_difference(outputs, reference)
    [difference] = feedback["results"]
    assert difference["key"] == "deficit_difference"
    assert difference["score"] == pytest.approx(100 * 32 / 130)
    assert difference["comment"] == EXPLANATION


def test_claude_is_sent_both_estimates(monkeypatch: pytest.MonkeyPatch):
    """The request holds the agent's basis, the two tables and CBO's page."""
    model = fake_model(monkeypatch)
    outputs = sample_answer()
    reference = sample_reference()
    explain_deficit_difference(outputs, reference)
    (request,) = model.requests
    prompt = request[-1].text
    assert "Based on historical spending patterns." in prompt
    assert "| Direct Spending (Outlays) | 8 | 10 | 60 | 50 | 130 | 100 |" in prompt
    assert CBO_URL in prompt
    assert "# H.R. 1, Sample Act" in prompt


def test_a_failed_run_is_not_explained(monkeypatch: pytest.MonkeyPatch):
    """LangSmith's outputs for a failed run give no feedback, and Claude is not called."""
    model = fake_model(monkeypatch)
    reference = sample_reference()
    assert explain_deficit_difference({"output": None}, reference) == {"results": []}
    assert model.requests == []
