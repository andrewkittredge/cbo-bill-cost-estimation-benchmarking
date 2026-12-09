import json
from dataclasses import asdict, dataclass
from typing import Any
from unittest.mock import Mock

import pytest
from langchain_core.messages import AIMessage

from agent import agent as agent_module
from evals.cbo.compare_models.compare_models import compare_models
from evals.cbo.dataset.reference import Reference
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
    "lines": [],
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


def test_the_score_is_the_share_of_cbo_s_components_the_agent_has(monkeypatch: pytest.MonkeyPatch):
    """One of CBO's three has a component of the agent's: a name it lacks does not count."""
    comparison = sample_comparison()
    call = compared(comparison, monkeypatch)
    matched, *_ = call.scores["results"]
    assert matched["key"] == "lines_matched"
    assert matched["score"] == pytest.approx(1 / 3)
    assert "| Geological Survey " in matched["comment"]


def test_each_row_of_at_a_glance_cbo_gives_is_scored(monkeypatch: pytest.MonkeyPatch):
    """After the share, the agent's amount less CBO's for each row both have."""
    comparison = sample_comparison()
    call = compared(comparison, monkeypatch)
    _, *errors = call.scores["results"]
    keys = [error["key"] for error in errors]
    assert keys == [
        "error_direct_spending",
        "error_deficit",
        "error_spending_subject_to_appropriation",
    ]


def test_claude_is_sent_the_question_the_estimate_and_the_page(monkeypatch: pytest.MonkeyPatch):
    """The request holds all three, the estimate laid out as CBO's are."""
    comparison = sample_comparison()
    call = compared(comparison, monkeypatch)
    (request,) = call.model.requests
    prompt = request[-1].text
    assert INPUTS["question"] in prompt
    assert "### Geological Survey (`geological_survey`)" in prompt
    assert "Direct Spending (Outlays)" in prompt
    assert CBO_URL in prompt


def test_an_estimate_claude_could_not_read_gives_no_score(monkeypatch: pytest.MonkeyPatch):
    """CBO's figures are not written from memory: the comment says the estimate was not read."""
    call = compared(UNREAD, monkeypatch)
    assert call.scores == {
        "results": [{"key": "lines_matched", "comment": "The page could not be fetched."}]
    }


def test_a_failed_run_is_not_compared():
    """LangSmith's outputs for a failed run give no score."""
    reference = Reference(cbo_url=CBO_URL)
    reference_outputs = asdict(reference)
    assert compare_models(INPUTS, {"output": None}, reference_outputs) == {"results": []}
