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

DIRECT = "CBO counted a provision the agent left out."
APPROPRIATED = "The agent assumed slower spending."


def fake_model(monkeypatch: pytest.MonkeyPatch) -> FakeChatModel:
    """Put a fake that answers with the two explanations in place of the chat model."""
    answer = {"direct_spending": DIRECT, "spending_subject_to_appropriation": APPROPRIATED}
    call = {"name": "Explanation", "args": answer, "id": "call_1"}
    reply = AIMessage("", tool_calls=[call])
    model = FakeChatModel(responses=[reply], requests=[])
    fake = Mock(return_value=model)
    monkeypatch.setattr(module, "chat_model", fake)
    return model


def test_each_figure_gets_its_difference_with_claude_s_explanation(monkeypatch: pytest.MonkeyPatch):
    """A score is the logarithm of the factor between the agent's amount and CBO's, a comment the two amounts, the two tables, then what Claude answered."""
    fake_model(monkeypatch)
    outputs = sample_answer()
    reference = sample_reference()
    feedback = explain_estimate_difference(outputs, reference)
    [direct, appropriated] = feedback["results"]
    assert direct["key"] == "direct_spending_difference"
    expected = math.log10(130 / 100)
    assert direct["score"] == pytest.approx(expected)
    comment = direct["comment"]
    assert comment.startswith(
        "## Direct Spending (Outlays), 2027-2036: CBO Estimate: \\$130 million | LLM Analyst Estimate: \\$100 million\n\n"
    )
    assert "| Direct Spending (Outlays) | 8 | 60 | 130 | | Direct Spending (Outlays) | 10 | 50 | 100 |" in comment
    assert comment.endswith(f"\n\n{DIRECT}")
    assert appropriated["key"] == "spending_subject_to_appropriation_difference"
    expected = math.log10(659 / 426)
    assert appropriated["score"] == pytest.approx(expected)
    assert appropriated["comment"].endswith(f"\n\n{APPROPRIATED}")


def test_claude_is_sent_both_estimates_in_one_request(monkeypatch: pytest.MonkeyPatch):
    """The request holds the agent's basis, the two tables, the two figures and CBO's page."""
    model = fake_model(monkeypatch)
    outputs = sample_answer()
    reference = sample_reference()
    explain_estimate_difference(outputs, reference)
    (request,) = model.requests
    prompt = request[-1].text
    assert "Based on historical spending patterns." in prompt
    assert "| Direct Spending (Outlays) | 8 | 60 | 130 | | Direct Spending (Outlays) | 10 | 50 | 100 |" in prompt
    assert "Direct Spending (Outlays), 2027-2036: CBO 130, the analyst 100" in prompt
    assert "Spending Subject to Appropriation (Outlays), 2027-2031: CBO 659, the analyst 426" in prompt
    assert CBO_URL in prompt
    assert "# H.R. 1, Sample Act" in prompt


def test_a_figure_cbo_did_not_estimate_gets_no_feedback(monkeypatch: pytest.MonkeyPatch):
    """The other figure still gets its own, and Claude is told the figure is not estimated."""
    model = fake_model(monkeypatch)
    outputs = sample_answer()
    reference = sample_reference()
    reference["cbo"]["direct_spending"]["ten"] = None
    feedback = explain_estimate_difference(outputs, reference)
    [appropriated] = feedback["results"]
    assert appropriated["key"] == "spending_subject_to_appropriation_difference"
    (request,) = model.requests
    prompt = request[-1].text
    assert "Direct Spending (Outlays), 2027-2036: CBO not estimated, the analyst 100" in prompt


def test_an_example_made_before_the_two_figures_is_still_read(monkeypatch: pytest.MonkeyPatch):
    """Its outputs have the headline figure and the deficit's row, and not the two columns: the table is what is read."""
    fake_model(monkeypatch)
    outputs = sample_answer()
    reference = sample_reference()
    del reference["CBO_direct_spending"]
    del reference["CBO_spending_subject_to_appropriation"]
    reference["CBO_estimate"] = 130
    reference["cbo"]["deficit"] = {"first": 8, "five": 60, "ten": 130}
    feedback = explain_estimate_difference(outputs, reference)
    [direct, appropriated] = feedback["results"]
    assert direct["score"] == pytest.approx(math.log10(130 / 100))
    assert appropriated["score"] == pytest.approx(math.log10(659 / 426))


def test_a_failed_run_is_not_explained(monkeypatch: pytest.MonkeyPatch):
    """LangSmith's outputs for a failed run give no feedback, and Claude is not called."""
    model = fake_model(monkeypatch)
    reference = sample_reference()
    assert explain_estimate_difference({"output": None}, reference) == {"results": []}
    assert model.requests == []
