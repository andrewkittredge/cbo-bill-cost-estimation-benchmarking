import json
from functools import partial
from typing import Any

import pytest
from langchain_core.messages import AIMessageChunk

from agent import agent as agent_module
from agent.llm_error import LLMError
from agent.models.cost_estimate import CostEstimate
from agent.prepare_estimate import prepare_estimate
from agent.prepared import Prepared
from tests.fake_chat_model import FakeChatModel
from tests.sample_estimate import sample_estimate

QUESTION = "Prepare a cost estimate of H.R. 1, Sample Act."
ASKED = "name: geological_survey\ntitle: Geological Survey"


def same(model: FakeChatModel) -> FakeChatModel:
    """Stands in for `chat_model`: the model the test made."""
    return model


def one_component() -> CostEstimate:
    """The sample estimate cut down to one component, so one researcher runs."""
    estimate = sample_estimate()
    estimate.outline.components = estimate.outline.components[:1]
    estimate.line_items = estimate.line_items[:1]
    return estimate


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


def prepared_by(monkeypatch: pytest.MonkeyPatch, model: FakeChatModel) -> Prepared:
    """Have the agent, on the model, prepare the estimate."""
    shared = partial(same, model)
    monkeypatch.setattr(agent_module, "chat_model", shared)
    return prepare_estimate(QUESTION)


def test_the_estimate_is_outlined_then_its_component_estimated(monkeypatch: pytest.MonkeyPatch):
    """The modeler's outline and the researcher's line item are the estimate."""
    estimate = one_component()
    outline = estimate.outline.model_dump()
    item = estimate.line_items[0].model_dump()
    said = {"reply": "The bill would cost $426 million."}
    replies = [
        delegation("outlines_estimate", QUESTION, "call_1"),
        reply(outline),
        delegation("estimates_component", ASKED, "call_2"),
        reply(item),
        reply(said),
    ]
    model = FakeChatModel(responses=replies, requests=[])
    prepared = prepared_by(monkeypatch, model)
    assert prepared == Prepared("The bill would cost $426 million.", estimate)
    _, of_modeler, _, of_researcher, _ = model.requests
    assert of_modeler[-1].content == QUESTION
    assert of_researcher[-1].content == ASKED


def test_a_line_item_for_no_component_is_left_out(monkeypatch: pytest.MonkeyPatch):
    """A researcher that names a component the outline lacks adds nothing."""
    estimate = one_component()
    outline = estimate.outline.model_dump()
    item = estimate.line_items[0].model_dump()
    item["name"] = "something_else"
    said = {"reply": "Done."}
    replies = [
        delegation("outlines_estimate", QUESTION, "call_1"),
        reply(outline),
        delegation("estimates_component", ASKED, "call_2"),
        reply(item),
        reply(said),
    ]
    model = FakeChatModel(responses=replies, requests=[])
    prepared = prepared_by(monkeypatch, model)
    assert prepared.estimate.line_items == []


def test_a_subagent_s_refusal_fails_the_call(monkeypatch: pytest.MonkeyPatch):
    """An outline Claude declined to write is not handed back as an answer."""
    replies = [delegation("outlines_estimate", QUESTION, "call_1"), reply({}, "refusal")]
    model = FakeChatModel(responses=replies, requests=[])
    with pytest.raises(LLMError, match="declined"):
        prepared_by(monkeypatch, model)


def test_an_answer_without_an_outline_is_an_error(monkeypatch: pytest.MonkeyPatch):
    """An agent that answers without asking the modeler has prepared nothing."""
    said = {"reply": "It costs about $150 million."}
    model = FakeChatModel(responses=[reply(said)], requests=[])
    with pytest.raises(LLMError, match="did not outline an estimate"):
        prepared_by(monkeypatch, model)
