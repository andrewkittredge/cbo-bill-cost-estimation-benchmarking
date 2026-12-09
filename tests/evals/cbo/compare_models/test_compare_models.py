import re
from dataclasses import asdict, dataclass
from typing import Any
from unittest.mock import Mock

import pytest
from langchain_core.messages import AIMessage

from agent import agent as agent_module
from agent.models.node import Node
from evals.cbo.compare_models.compare_models import compare_models
from evals.cbo.dataset.reference import Reference
from evals.cbo.run_model.answer import Answer
from tests.fake_chat_model import FakeChatModel

INPUTS = {"question": "How much would the bill change direct spending?"}
CBO_URL = "https://www.cbo.gov/publication/1"
COMPARISON = """\
{"read_estimate": true, "comment": "", "cbo_formula": "cost = veterans * payment", "lines": [\
{"quantity": "Veterans paid", "cbo_name": "veterans", "cbo_value": 54000, "cbo_unit": "people", \
"model_name": "retirees", "note": "CBO counts more."}, \
{"quantity": "Payment to each", "cbo_name": "payment", "cbo_value": 0.02, \
"cbo_unit": "million USD", "model_name": "", "note": "The model has a total instead."}, \
{"quantity": "Total", "cbo_name": "cost", "cbo_value": 1080, "cbo_unit": "million USD", \
"model_name": "made_up", "note": "Same figure."}]}"""
UNREAD = """\
{"read_estimate": false, "comment": "The page could not be fetched.", "cbo_formula": "", \
"lines": []}"""


@dataclass
class Compared:
    """One call of the evaluator: what it returned and what Claude was sent."""

    scores: dict[str, Any]
    model: FakeChatModel


def compared(formula: str, comparison: str, monkeypatch: pytest.MonkeyPatch) -> Compared:
    """Compare a model with this formula, a fake Claude answering with this comparison."""
    reply = AIMessage(comparison)
    model = FakeChatModel(responses=[reply], requests=[])
    fake = Mock(return_value=model)
    monkeypatch.setattr(agent_module, "chat_model", fake)
    total = Node(expression="retirees * 2", unit="million USD")
    retirees = Node(description="Retirees paid", unit="people", value=500)
    answer = Answer(
        question_type="formula",
        reply="",
        formula=formula,
        value=1000,
        unit="million USD",
        millions=1000,
        nodes={"total": total, "retirees": retirees},
        pages=[],
    )
    outputs = asdict(answer)
    reference = Reference(cbo_millions=5, cbo_url=CBO_URL)
    reference_outputs = asdict(reference)
    scores = compare_models(INPUTS, outputs, reference_outputs)
    return Compared(scores, model)


def test_the_score_is_the_share_of_cbo_s_lines_the_model_has(monkeypatch: pytest.MonkeyPatch):
    """One of CBO's three quantities has a variable of the model: a name it lacks does not count."""
    call = compared("total = retirees * 2", COMPARISON, monkeypatch)
    (score,) = call.scores["results"]
    assert score["key"] == "lines_matched"
    assert score["score"] == pytest.approx(1 / 3)


def test_the_comment_is_the_comparison_as_markdown(monkeypatch: pytest.MonkeyPatch):
    """Both formulas and a row per line, the agent's value taken from the model."""
    call = compared("total = retirees * 2", COMPARISON, monkeypatch)
    (score,) = call.scores["results"]
    comment = re.sub(" +", " ", score["comment"])
    assert "cost = veterans * payment" in comment
    assert "total = retirees * 2" in comment
    assert "| 54,000 people | retirees | 500 people |" in comment


def test_claude_is_sent_the_question_the_model_and_the_page(monkeypatch: pytest.MonkeyPatch):
    """The request holds all three, each variable with the value it comes to."""
    call = compared("total = retirees * 2", COMPARISON, monkeypatch)
    (request,) = call.model.requests
    prompt = request[-1].text
    assert INPUTS["question"] in prompt
    assert "- total: 1000.0 million USD." in prompt
    assert "- retirees: 500.0 people. Retirees paid" in prompt
    assert CBO_URL in prompt


def test_an_estimate_claude_could_not_read_gives_no_score(monkeypatch: pytest.MonkeyPatch):
    """CBO's model is not written from memory: the comment says the estimate was not read."""
    call = compared("total = retirees * 2", UNREAD, monkeypatch)
    assert call.scores == {
        "results": [{"key": "lines_matched", "comment": "The page could not be fetched."}]
    }


def test_a_model_without_a_formula_is_not_compared(monkeypatch: pytest.MonkeyPatch):
    """A question that got no formula has no lines to match."""
    call = compared("", COMPARISON, monkeypatch)
    assert call.scores == {"results": []}
    assert call.model.requests == []


def test_a_failed_run_is_not_compared():
    """LangSmith's outputs for a failed run give no score."""
    reference = Reference(cbo_millions=5, cbo_url=CBO_URL)
    reference_outputs = asdict(reference)
    assert compare_models(INPUTS, {"output": None}, reference_outputs) == {"results": []}
