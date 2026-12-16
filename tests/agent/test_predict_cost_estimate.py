import json
from typing import Any
from unittest.mock import Mock

import pytest
from langchain.agents.structured_output import StructuredOutputValidationError
from langchain_core.exceptions import ModelRefusalError
from langchain_core.messages import AIMessageChunk
from langchain_core.tools import StructuredTool
from pydantic import BaseModel

from agent import build_graph as graph_module
from agent.models.at_a_glance_table import AtAGlanceTable
from agent.models.effects import Effects
from agent.models.legislation import Legislation
from agent.models.research import Research
from agent.predict_cost_estimate import predict_cost_estimate
from tests.fake_chat_model import FakeChatModel
from tests.sample_glance import sample_glance

BILL = "H.R. 1, Sample Act"
VERSION = "As ordered reported on July 21, 2026"
BILL_TEXT = "A BILL To appropriate $100,000,000 for samples."

# The definition of the API's web search, as a caller gives it.
SEARCH: dict[str, Any] = {"type": "web_search_20260318", "name": "web_search"}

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


# The id of the model the subagents are asked to use.
MODEL_NAME = "claude-sample-1"


def reply(fields: dict[str, Any]) -> AIMessageChunk:
    """A reply of one text block, the fields as JSON."""
    text = json.dumps(fields)
    block = {"type": "text", "text": text, "index": 0}
    return AIMessageChunk(content=[block], response_metadata={"stop_reason": "end_turn"})


def refusal() -> AIMessageChunk:
    """A reply Claude declined to write, as the Anthropic API reports one."""
    metadata = {"stop_reason": "refusal", "model_provider": "anthropic"}
    return AIMessageChunk(content=[], response_metadata=metadata)


def answers() -> list[AIMessageChunk]:
    """The answers of the four steps' subagents, in the order the steps run."""
    glance = sample_glance()
    table = glance.model_dump()
    return [reply(LEGISLATION), reply(RESEARCH), reply(EFFECTS), reply(table)]


def reading(path: str, call_id: str) -> AIMessageChunk:
    """A reply that reads this file."""
    args = {"file_path": path}
    block = {"type": "tool_use", "name": "read_file", "id": call_id, "input": args, "index": 0}
    call = {"name": "read_file", "args": args, "id": call_id}
    return AIMessageChunk(content=[block], tool_calls=[call])


def read(url: str) -> str:
    """Stands in for the fetch: the page is its own address."""
    return url


def sent(name: str, answer: BaseModel) -> str:
    """An answer as a later step is sent it: its JSON, in tags named for it."""
    written = answer.model_dump_json(indent=2)
    return f"<{name}>\n{written}\n</{name}>"


def predicted_by(monkeypatch: pytest.MonkeyPatch, model: FakeChatModel) -> AtAGlanceTable:
    """Have the graph's subagents, on the model, predict the table.

    The fake stands in for `chat_model`, which must be asked for `MODEL_NAME`.
    """
    shared = Mock(return_value=model)
    monkeypatch.setattr(graph_module, "chat_model", shared)
    fetch = StructuredTool.from_function(read, name="leak_resistant_web_fetch", description="Fetch a page.")
    glance = predict_cost_estimate(BILL, VERSION, BILL_TEXT, MODEL_NAME, fetch, SEARCH)
    shared.assert_called_once_with(MODEL_NAME)
    return glance


def test_the_table_is_the_writer_s_answer(monkeypatch: pytest.MonkeyPatch):
    """Each step's subagent is run once, and the table is the last one's answer."""
    model = FakeChatModel(responses=answers(), requests=[])
    glance = predicted_by(monkeypatch, model)
    assert glance == sample_glance()
    assert len(model.requests) == 4


def test_each_step_is_sent_the_bill_its_version_and_the_answers_it_needs(monkeypatch: pytest.MonkeyPatch):
    """An answer goes on as the JSON of what its subagent answered, not as a model's copy."""
    model = FakeChatModel(responses=answers(), requests=[])
    predicted_by(monkeypatch, model)
    answered = Legislation.model_validate(LEGISLATION)
    legislation = sent("legislation", answered)
    found = Research.model_validate(RESEARCH)
    research = sent("research", found)
    worked_out = Effects.model_validate(EFFECTS)
    effects = sent("effects", worked_out)
    messages = [request[-1].content for request in model.requests]
    named = f"Bill: {BILL}\nVersion: {VERSION}"
    assert messages == [
        named,
        f"{named}\n\n{legislation}",
        f"{named}\n\n{legislation}\n\n{research}",
        f"{named}\n\n{legislation}\n\n{effects}",
    ]


def test_the_reader_reads_the_bill_s_text_from_its_file(monkeypatch: pytest.MonkeyPatch):
    """The text the caller gave is what the reader's `read_file` returns."""
    replies = [reading("/bill.md", "call_1"), *answers()]
    model = FakeChatModel(responses=replies, requests=[])
    predicted_by(monkeypatch, model)
    after_reading = model.requests[1]
    assert BILL_TEXT in after_reading[-1].content


def test_a_later_step_has_the_bill_s_text_too(monkeypatch: pytest.MonkeyPatch):
    """Every subagent starts with the file, not only the first: here the analyst reads it."""
    legislation, research, effects, table = answers()
    replies = [legislation, research, reading("/bill.md", "call_1"), effects, table]
    model = FakeChatModel(responses=replies, requests=[])
    predicted_by(monkeypatch, model)
    after_reading = model.requests[3]
    assert BILL_TEXT in after_reading[-1].content


def test_a_subagent_s_refusal_fails_the_call(monkeypatch: pytest.MonkeyPatch):
    """A request Claude declined stops the run: the steps after it are not run."""
    model = FakeChatModel(responses=[refusal()], requests=[])
    with pytest.raises(ModelRefusalError):
        predicted_by(monkeypatch, model)
    assert len(model.requests) == 1


def test_an_answer_not_in_its_form_stops_the_run(monkeypatch: pytest.MonkeyPatch):
    """Research with no `missing` does not fit the researcher's form, and the analyst is not run."""
    incomplete = {"findings": [FINDING]}
    replies = [reply(LEGISLATION), reply(incomplete)]
    model = FakeChatModel(responses=replies, requests=[])
    with pytest.raises(StructuredOutputValidationError):
        predicted_by(monkeypatch, model)
    assert len(model.requests) == 2
