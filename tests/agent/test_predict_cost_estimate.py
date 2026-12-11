import json
from functools import partial
from typing import Any

import pytest
from langchain.agents.structured_output import StructuredOutputValidationError
from langchain_core.messages import AIMessageChunk
from langchain_core.tools import StructuredTool

from agent import build_deep_agent as agent_module
from agent.models.reply import Reply
from agent.predict_cost_estimate import predict_cost_estimate
from tests.fake_chat_model import FakeChatModel
from tests.sample_glance import sample_glance

QUESTION = "Predict the At a Glance table of CBO's cost estimate of H.R. 1, Sample Act."
BILL_TEXT = "A BILL To appropriate $100,000,000 for samples."

# The answers of the first three steps' subagents.
PROVISION = {
    "section": "Section 2, grants",
    "change": "Authorizes $100 million a year for grants.",
    "row": "spending_subject_to_appropriation",
    "reason": "It authorizes appropriations.",
}
LEGISLATION: dict[str, Any] = {
    "bill": "H.R. 1, Sample Act",
    "version": "As ordered reported on July 21, 2026",
    "first_year": 2027,
    "provisions": [PROVISION],
    "notes": "",
}
FINDING = {
    "section": "Section 2, grants",
    "finding": "The program was appropriated $90 million for 2026.",
    "source": "https://example.gov/budget",
}
RESEARCH: dict[str, Any] = {"findings": [FINDING], "missing": ""}
EFFECT = {
    "section": "Section 2, grants",
    "row": "spending_subject_to_appropriation",
    "amounts": {"first": 67.0, "five": 426.0, "ten": 460.0},
    "method": "Assumes the amounts authorized are appropriated.",
}
EFFECTS: dict[str, Any] = {"effects": [EFFECT]}


def same(model: FakeChatModel) -> FakeChatModel:
    """Stands in for `chat_model`: the model the test made."""
    return model


def reply(fields: dict[str, Any], stop_reason: str = "end_turn") -> AIMessageChunk:
    """A reply of one text block, the fields as JSON, that stopped for this reason."""
    text = json.dumps(fields)
    block = {"type": "text", "text": text, "index": 0}
    return AIMessageChunk(content=[block], response_metadata={"stop_reason": stop_reason})


def delegation(subagent: str, description: str, call_id: str) -> AIMessageChunk:
    """A reply of the agent that hands this to a subagent."""
    task = {"description": description, "subagent_type": subagent}
    block = {"type": "tool_use", "name": "task", "id": call_id, "input": task, "index": 0}
    call = {"name": "task", "args": task, "id": call_id}
    return AIMessageChunk(content=[block], tool_calls=[call])


def reading(path: str, call_id: str) -> AIMessageChunk:
    """A reply that reads this file."""
    args = {"file_path": path}
    block = {"type": "tool_use", "name": "read_file", "id": call_id, "input": args, "index": 0}
    call = {"name": "read_file", "args": args, "id": call_id}
    return AIMessageChunk(content=[block], tool_calls=[call])


def read(url: str) -> str:
    """Stands in for the fetch: the page is its own address."""
    return url


def predicted_by(monkeypatch: pytest.MonkeyPatch, model: FakeChatModel) -> Reply:
    """Have the agent, on the model, predict the table."""
    shared = partial(same, model)
    monkeypatch.setattr(agent_module, "chat_model", shared)
    fetch = StructuredTool.from_function(read, name="web_fetch", description="Fetch a page.")
    return predict_cost_estimate(QUESTION, BILL_TEXT, fetch)


def test_the_table_is_in_the_agent_s_answer(monkeypatch: pytest.MonkeyPatch):
    """Each step's subagent is called in turn, and the table is read from the agent's answer."""
    glance = sample_glance()
    table = glance.model_dump()
    said = {"reply": "The bill would cost $100 million.", "glance": table}
    replies = [
        delegation("understands_legislation", QUESTION, "call_1"),
        reply(LEGISLATION),
        delegation("researches_effects", QUESTION, "call_2"),
        reply(RESEARCH),
        delegation("quantifies_effects", QUESTION, "call_3"),
        reply(EFFECTS),
        delegation("communicates_results", QUESTION, "call_4"),
        reply(table),
        reply(said),
    ]
    model = FakeChatModel(responses=replies, requests=[])
    response = predicted_by(monkeypatch, model)
    assert response == Reply(reply="The bill would cost $100 million.", glance=glance)
    of_subagents = model.requests[1::2]
    sent = [request[-1].content for request in of_subagents]
    assert sent == [QUESTION, QUESTION, QUESTION, QUESTION]
    # The agent is handed each step's answer, to pass on to the next.
    after_reader = model.requests[2]
    assert json.loads(after_reader[-1].content) == LEGISLATION


def test_the_reader_reads_the_bill_s_text_from_its_file(monkeypatch: pytest.MonkeyPatch):
    """The text the caller gave is what the reader's `read_file` returns."""
    replies = [
        delegation("understands_legislation", QUESTION, "call_1"),
        reading("/bill.md", "call_2"),
        reply({}, "refusal"),
    ]
    model = FakeChatModel(responses=replies, requests=[])
    with pytest.raises(StructuredOutputValidationError):
        predicted_by(monkeypatch, model)
    _, _, after_reading = model.requests
    assert BILL_TEXT in after_reading[-1].content


def test_the_subagent_s_refusal_fails_the_call(monkeypatch: pytest.MonkeyPatch):
    """An answer Claude declined to write is not handed back as an answer."""
    replies = [delegation("understands_legislation", QUESTION, "call_1"), reply({}, "refusal")]
    model = FakeChatModel(responses=replies, requests=[])
    with pytest.raises(StructuredOutputValidationError):
        predicted_by(monkeypatch, model)


def test_an_answer_without_a_table_is_an_error(monkeypatch: pytest.MonkeyPatch):
    """A reply with no table does not fit the agent's answer form."""
    said = {"reply": "It costs about $150 million."}
    model = FakeChatModel(responses=[reply(said)], requests=[])
    with pytest.raises(StructuredOutputValidationError):
        predicted_by(monkeypatch, model)
