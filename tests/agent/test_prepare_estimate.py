import json
from functools import partial
from typing import Any

import pytest
from langchain.agents.structured_output import StructuredOutputValidationError
from langchain_core.messages import AIMessageChunk
from langchain_core.tools import StructuredTool

from agent import build_deep_agent as agent_module
from agent.estimate.prepared import Prepared
from agent.llm.llm_error import LLMError
from agent.prepare_estimate import prepare_estimate
from tests.fake_chat_model import FakeChatModel
from tests.sample_glance import sample_glance

QUESTION = "Predict the At a Glance table of CBO's cost estimate of H.R. 1, Sample Act."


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


def read(url: str) -> str:
    """Stands in for the fetch: the page is its own address."""
    return url


def prepared_by(monkeypatch: pytest.MonkeyPatch, model: FakeChatModel) -> Prepared:
    """Have the agent, on the model, predict the table."""
    shared = partial(same, model)
    monkeypatch.setattr(agent_module, "chat_model", shared)
    fetch = StructuredTool.from_function(read, name="web_fetch", description="Fetch a page.")
    return prepare_estimate(QUESTION, fetch)


def test_the_table_is_the_estimator_s_answer(monkeypatch: pytest.MonkeyPatch):
    """The estimator is sent the request, and its answer is the table."""
    glance = sample_glance()
    table = glance.model_dump()
    said = {"reply": "The bill would cost $100 million."}
    replies = [delegation("estimates_bill", QUESTION, "call_1"), reply(table), reply(said)]
    model = FakeChatModel(responses=replies, requests=[])
    prepared = prepared_by(monkeypatch, model)
    assert prepared == Prepared("The bill would cost $100 million.", glance)
    _, of_estimator, _ = model.requests
    assert of_estimator[-1].content == QUESTION


def test_the_subagent_s_refusal_fails_the_call(monkeypatch: pytest.MonkeyPatch):
    """A table Claude declined to write is not handed back as an answer."""
    replies = [delegation("estimates_bill", QUESTION, "call_1"), reply({}, "refusal")]
    model = FakeChatModel(responses=replies, requests=[])
    with pytest.raises(StructuredOutputValidationError):
        prepared_by(monkeypatch, model)


def test_an_answer_without_a_table_is_an_error(monkeypatch: pytest.MonkeyPatch):
    """An agent that answers without asking the estimator has predicted nothing."""
    said = {"reply": "It costs about $150 million."}
    model = FakeChatModel(responses=[reply(said)], requests=[])
    with pytest.raises(LLMError, match="did not have the bill estimated"):
        prepared_by(monkeypatch, model)
