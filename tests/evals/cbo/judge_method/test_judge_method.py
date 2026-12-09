from dataclasses import asdict, dataclass
from typing import Any
from unittest.mock import Mock

import pytest
from langchain_core.messages import AIMessage

from agent import agent as agent_module
from evals.cbo.dataset.reference import Reference
from evals.cbo.judge_method.judge_method import judge_method
from tests.fake_chat_model import FakeChatModel
from tests.sample_answer import sample_answer

INPUTS = {"question": "Prepare a cost estimate of H.R. 1, Sample Act."}
CBO_URL = "https://www.cbo.gov/publication/1"
VERDICT = """\
{"read_estimate": true, "comment": "Both count veterans and what each is paid.", \
"method_match": 4}"""
UNREAD = """\
{"read_estimate": false, "comment": "The page could not be fetched.", "method_match": 1}"""


@dataclass
class Judged:
    """One call of the evaluator: what it returned and what Claude was sent."""

    scores: dict[str, Any]
    model: FakeChatModel


def judged(verdict: str, monkeypatch: pytest.MonkeyPatch) -> Judged:
    """Judge the sample estimate, a fake Claude answering with this verdict."""
    reply = AIMessage(verdict)
    model = FakeChatModel(responses=[reply], requests=[])
    fake = Mock(return_value=model)
    monkeypatch.setattr(agent_module, "chat_model", fake)
    outputs = sample_answer()
    reference = Reference(cbo_url=CBO_URL)
    reference_outputs = asdict(reference)
    scores = judge_method(INPUTS, outputs, reference_outputs)
    return Judged(scores, model)


def test_the_verdict_is_the_score_and_its_comment(monkeypatch: pytest.MonkeyPatch):
    """Claude's mark is the score, with its comment."""
    call = judged(VERDICT, monkeypatch)
    comment = "Both count veterans and what each is paid."
    assert call.scores == {"results": [{"key": "method_match", "score": 4, "comment": comment}]}


def test_claude_is_sent_the_question_the_estimate_and_the_page(monkeypatch: pytest.MonkeyPatch):
    """The request holds all three."""
    call = judged(VERDICT, monkeypatch)
    (request,) = call.model.requests
    prompt = request[-1].text
    assert INPUTS["question"] in prompt
    assert "### Survivor Benefits (`survivor_benefits`)" in prompt
    assert "Based on historical spending patterns." in prompt
    assert CBO_URL in prompt


def test_an_estimate_claude_could_not_read_gives_no_mark(monkeypatch: pytest.MonkeyPatch):
    """The method is not marked from memory: the comment says the estimate was not read."""
    call = judged(UNREAD, monkeypatch)
    assert call.scores == {
        "results": [{"key": "method_match", "comment": "The page could not be fetched."}]
    }


def test_a_failed_run_is_not_judged():
    """LangSmith's outputs for a failed run give no score."""
    reference = Reference(cbo_url=CBO_URL)
    reference_outputs = asdict(reference)
    assert judge_method(INPUTS, {"output": None}, reference_outputs) == {"results": []}
