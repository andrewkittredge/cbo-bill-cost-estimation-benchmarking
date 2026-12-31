import math
from unittest.mock import Mock

import pytest
from langchain_core.messages import AIMessage

from evaluate.judges.estimate import explain_estimate_difference as module
from evaluate.judges.estimate.explain_estimate_difference import (
    explain_estimate_difference,
)
from tests.fake_chat_model import FakeChatModel
from tests.sample_answer import sample_answer
from tests.sample_reference import CBO_URL, sample_reference

EXPLANATION = "CBO counted a provision the agent left out."


def fake_model(monkeypatch: pytest.MonkeyPatch) -> FakeChatModel:
    """Put a fake that answers with the explanation in place of the chat model."""
    answer = {"explanation": EXPLANATION}
    call = {"name": "Explanation", "args": answer, "id": "call_1"}
    reply = AIMessage("", tool_calls=[call])
    model = FakeChatModel(responses=[reply], requests=[])
    fake = Mock(return_value=model)
    monkeypatch.setattr(module, "chat_model", fake)
    return model


def test_the_total_cost_gets_its_difference_with_claude_s_explanation(monkeypatch: pytest.MonkeyPatch):
    """The score is the logarithm of the factor between the two totals, the comment the two totals, the two tables, then what Claude answered."""
    fake_model(monkeypatch)
    outputs = sample_answer()
    reference = sample_reference()
    difference = explain_estimate_difference(outputs, reference)
    assert difference.key == "total_cost_difference"
    expected = math.log10(724 / 475)
    assert difference.score == pytest.approx(expected)
    comment = difference.comment
    assert comment.startswith(
        "## Total Cost: CBO Estimate: \\$724 million | LLM Analyst Estimate: \\$475 million\n\n"
    )
    assert "| Direct Spending (Outlays) | 8 | 60 | 130 | | Direct Spending (Outlays) | 10 | 50 | 100 |" in comment
    assert comment.endswith(f"\n\n{EXPLANATION}")


def test_claude_is_sent_both_estimates_in_one_request(monkeypatch: pytest.MonkeyPatch):
    """The request holds the agent's basis, the two tables, the two totals and CBO's page."""
    model = fake_model(monkeypatch)
    outputs = sample_answer()
    reference = sample_reference()
    explain_estimate_difference(outputs, reference)
    (request,) = model.requests
    prompt = request[-1].text
    assert "Based on historical spending patterns." in prompt
    assert "| Direct Spending (Outlays) | 8 | 60 | 130 | | Direct Spending (Outlays) | 10 | 50 | 100 |" in prompt
    assert "plus spending subject to appropriation): CBO 724, the analyst 475" in prompt
    assert CBO_URL in prompt
    assert "# H.R. 1, Sample Act" in prompt


def test_a_table_cbo_estimates_over_ten_years_is_scored_there(monkeypatch: pytest.MonkeyPatch):
    """Once CBO gives its spending subject to appropriation over ten years, both totals are of the third column."""
    fake_model(monkeypatch)
    outputs = sample_answer()
    reference = sample_reference()
    reference["cbo"]["spending_subject_to_appropriation"]["ten"] = 900
    difference = explain_estimate_difference(outputs, reference)
    cbo_total = 130 + 11 + 900
    agent_total = 100 - 2 + 460
    assert difference.score == pytest.approx(math.log10(cbo_total / agent_total))


def test_a_total_cbo_did_not_estimate_gets_no_score(monkeypatch: pytest.MonkeyPatch):
    """A row CBO estimates over neither period leaves no total: the comment says so, and Claude is not called."""
    model = fake_model(monkeypatch)
    outputs = sample_answer()
    reference = sample_reference()
    reference["cbo"]["direct_spending"]["five"] = None
    reference["cbo"]["direct_spending"]["ten"] = None
    difference = explain_estimate_difference(outputs, reference)
    assert difference.key == "total_cost_difference"
    assert difference.score is None
    assert difference.comment == module.NO_CBO_TOTAL
    assert model.requests == []


def test_a_total_the_agent_did_not_give_gets_no_score(monkeypatch: pytest.MonkeyPatch):
    """A row the agent gave no amount for, in the column CBO's total is read in, leaves no total either."""
    model = fake_model(monkeypatch)
    outputs = sample_answer()
    outputs["glance"]["table"]["revenues"]["five"] = None
    reference = sample_reference()
    difference = explain_estimate_difference(outputs, reference)
    assert difference.key == "total_cost_difference"
    assert difference.score is None
    assert difference.comment == module.NO_AGENT_TOTAL
    assert model.requests == []


def test_an_example_made_before_the_total_cost_is_still_read(monkeypatch: pytest.MonkeyPatch):
    """Its outputs have the figures scored before and the deficit's row, and not the total: the table is what is read."""
    fake_model(monkeypatch)
    outputs = sample_answer()
    reference = sample_reference()
    del reference["CBO_total_cost"]
    reference["CBO_estimate"] = 130
    reference["CBO_direct_spending"] = 130
    reference["CBO_spending_subject_to_appropriation"] = 659
    reference["cbo"]["deficit"] = {"first": 8, "five": 60, "ten": 130}
    difference = explain_estimate_difference(outputs, reference)
    assert difference.score == pytest.approx(math.log10(724 / 475))


def test_a_failed_run_is_not_explained(monkeypatch: pytest.MonkeyPatch):
    """LangSmith's outputs for a failed run get no score: the comment says the run failed, and Claude is not called."""
    model = fake_model(monkeypatch)
    reference = sample_reference()
    difference = explain_estimate_difference({"output": None}, reference)
    assert difference.key == "total_cost_difference"
    assert difference.score is None
    assert difference.comment == module.RUN_FAILED
    assert model.requests == []
