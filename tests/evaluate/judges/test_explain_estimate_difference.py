import math
from unittest.mock import Mock

import pytest
from langchain_core.messages import AIMessage

from evaluate.judges import explain_estimate_difference as module
from evaluate.judges.explain_estimate_difference import (
    explain_estimate_difference,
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
    """Its score is the logarithm of the factor between the agent's figure and `CBO_estimate`, its comment the two figures, the two tables, then what Claude answered."""
    fake_model(monkeypatch)
    outputs = sample_answer()
    reference = sample_reference()
    feedback = explain_estimate_difference(outputs, reference)
    [difference] = feedback["results"]
    assert difference["key"] == "estimate_difference"
    expected = math.log10(130 / 98)
    assert difference["score"] == pytest.approx(expected)
    comment = difference["comment"]
    assert comment.startswith("## CBO Estimate: \\$130 million | LLM Analyst Estimate: \\$98 million\n\n")
    assert "| Direct Spending (Outlays) | 8 | 60 | 130 | | Direct Spending (Outlays) | 10 | 50 | 100 |" in comment
    assert comment.endswith(f"\n\n{EXPLANATION}")


def test_claude_is_sent_both_estimates(monkeypatch: pytest.MonkeyPatch):
    """The request holds the agent's basis, the two tables and CBO's page."""
    model = fake_model(monkeypatch)
    outputs = sample_answer()
    reference = sample_reference()
    explain_estimate_difference(outputs, reference)
    (request,) = model.requests
    prompt = request[-1].text
    assert "Based on historical spending patterns." in prompt
    assert "| Direct Spending (Outlays) | 8 | 60 | 130 | | Direct Spending (Outlays) | 10 | 50 | 100 |" in prompt
    assert "Increase or Decrease (-) in the Deficit, 2027-2036: CBO 130, the analyst 98" in prompt
    assert CBO_URL in prompt
    assert "# H.R. 1, Sample Act" in prompt


def test_appropriated_spending_is_scored_where_cbo_s_deficit_is_zero(monkeypatch: pytest.MonkeyPatch):
    """`CBO_estimate` is then CBO's 659 over five years, against the agent's 426."""
    model = fake_model(monkeypatch)
    outputs = sample_answer()
    reference = sample_reference()
    reference["cbo"]["deficit"] = {"first": 0, "five": 0, "ten": 0}
    reference["CBO_estimate"] = 659
    feedback = explain_estimate_difference(outputs, reference)
    [difference] = feedback["results"]
    expected = math.log10(659 / 426)
    assert difference["score"] == pytest.approx(expected)
    (request,) = model.requests
    prompt = request[-1].text
    assert "Spending Subject to Appropriation (Outlays), 2027-2031: CBO 659, the analyst 426" in prompt


def test_a_failed_run_is_not_explained(monkeypatch: pytest.MonkeyPatch):
    """LangSmith's outputs for a failed run give no feedback, and Claude is not called."""
    model = fake_model(monkeypatch)
    reference = sample_reference()
    assert explain_estimate_difference({"output": None}, reference) == {"results": []}
    assert model.requests == []
