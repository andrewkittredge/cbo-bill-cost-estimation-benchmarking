import json
from dataclasses import asdict, dataclass
from typing import Any
from unittest.mock import Mock

import pytest
from langchain_core.messages import AIMessage

from agent import agent as agent_module
from evals.cbo.dataset.reference import Reference
from evals.cbo.judges.compare_models.compare_models import compare_models
from tests.fake_chat_model import FakeChatModel
from tests.sample_answer import sample_answer
from tests.sample_comparison import sample_comparison

INPUTS = {"question": "Prepare a cost estimate of H.R. 1, Sample Act."}
CBO_URL = "https://www.cbo.gov/publication/1"
NO_FIGURES = {"first": None, "five": None, "ten": None}
UNREAD = {
    "read_estimate": False,
    "comment": "The page could not be fetched.",
    "first_year": 0,
    "direct_spending": NO_FIGURES,
    "revenues": NO_FIGURES,
    "deficit": NO_FIGURES,
    "spending_subject_to_appropriation": NO_FIGURES,
}


@dataclass
class Compared:
    """One call of the evaluator: what it returned and what Claude was sent."""

    scores: dict[str, Any]
    model: FakeChatModel


def compared(comparison: dict[str, Any], monkeypatch: pytest.MonkeyPatch) -> Compared:
    """Compare the sample estimate, a fake Claude answering with this comparison."""
    text = json.dumps(comparison)
    reply = AIMessage(text)
    model = FakeChatModel(responses=[reply], requests=[])
    fake = Mock(return_value=model)
    monkeypatch.setattr(agent_module, "chat_model", fake)
    outputs = sample_answer()
    reference = Reference(cbo_url=CBO_URL)
    reference_outputs = asdict(reference)
    scores = compare_models(INPUTS, outputs, reference_outputs)
    return Compared(scores, model)


def test_the_first_feedback_is_the_two_boxes_side_by_side(monkeypatch: pytest.MonkeyPatch):
    """It has no score: its comment is the comparison as markdown."""
    comparison = sample_comparison()
    call = compared(comparison, monkeypatch)
    boxes, *_ = call.scores["results"]
    assert boxes["key"] == "at_a_glance"
    assert "score" not in boxes
    assert "| Direct Spending (Outlays) | 8 | 10 | 60 | 50 | 130 | 100 |" in boxes["comment"]


def test_each_row_of_at_a_glance_cbo_gives_is_scored(monkeypatch: pytest.MonkeyPatch):
    """After the boxes: CBO's amount, the agent's and the error, for each row CBO gives."""
    comparison = sample_comparison()
    call = compared(comparison, monkeypatch)
    _, *scores = call.scores["results"]
    keys = [score["key"] for score in scores]
    assert keys == [
        "direct_spending_agent",
        "direct_spending_cbo",
        "direct_spending_error",
        "deficit_agent",
        "deficit_cbo",
        "deficit_error",
        "spending_subject_to_appropriation_agent",
        "spending_subject_to_appropriation_cbo",
        "spending_subject_to_appropriation_error",
    ]


def test_claude_is_sent_the_question_and_the_page_not_the_estimate(monkeypatch: pytest.MonkeyPatch):
    """Claude copies CBO's box without seeing the agent's figures."""
    comparison = sample_comparison()
    call = compared(comparison, monkeypatch)
    (request,) = call.model.requests
    prompt = request[-1].text
    assert INPUTS["question"] in prompt
    assert CBO_URL in prompt
    assert "Based on historical spending patterns." not in prompt


def test_an_estimate_claude_could_not_read_gives_no_score(monkeypatch: pytest.MonkeyPatch):
    """CBO's figures are not written from memory: the comment says the estimate was not read."""
    call = compared(UNREAD, monkeypatch)
    assert call.scores == {
        "results": [{"key": "at_a_glance", "comment": "The page could not be fetched."}]
    }


def test_a_failed_run_is_not_compared():
    """LangSmith's outputs for a failed run give no score."""
    reference = Reference(cbo_url=CBO_URL)
    reference_outputs = asdict(reference)
    assert compare_models(INPUTS, {"output": None}, reference_outputs) == {"results": []}
