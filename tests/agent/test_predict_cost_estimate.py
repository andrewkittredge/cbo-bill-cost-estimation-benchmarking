import json
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any
from unittest.mock import Mock, call

import pytest
from langchain.agents.middleware import ToolCallRequest, wrap_tool_call
from langchain.agents.structured_output import StructuredOutputValidationError
from langchain_core.exceptions import ModelRefusalError
from langchain_core.messages import AIMessageChunk, ToolMessage
from langchain_core.tools import StructuredTool
from langgraph.types import Command
from pydantic import BaseModel

from agent import build_graph as graph_module
from agent.models.research import Research
from agent.predict_cost_estimate import predict_cost_estimate
from agent.subagents.page_reader.page_answer import PageAnswer
from agent.subagents.step_1_reader.legislation import Legislation
from agent.subagents.step_3_analyst.effects import Effects
from agent.subagents.step_4_writer.at_a_glance_table import AtAGlanceTable
from tests.fake_chat_model import FakeChatModel
from tests.sample_glance import sample_glance

BILL = "H.R. 1, Sample Act"
VERSION = "As ordered reported on July 21, 2026"
BILL_TEXT = "A BILL To appropriate $100,000,000 for samples."

SEARCH: dict[str, Any] = {"type": "web_search_20260318", "name": "web_search"}
"""The definition of the API's web search, as a caller gives it."""

PROVISION = {
    "section": "Section 2, grants",
    "change": "Authorizes $100 million a year for grants.",
    "row": "spending_subject_to_appropriation",
    "reason": "It authorizes appropriations.",
}
"""The provision in `LEGISLATION`."""

LEGISLATION: dict[str, Any] = {
    "bill": "H.R. 1, Sample Act",
    "version": "As ordered reported on July 21, 2026",
    "first_year": 2027,
    "provisions": [PROVISION],
    "notes": "",
}
"""The answer of the first step's subagent, the reader."""

FINDING = {
    "section": "Section 2, grants",
    "finding": "The program was appropriated $90 million for 2026.",
    "source": "https://example.gov/budget",
}
"""The finding in `RESEARCH`."""

RESEARCH: dict[str, Any] = {"findings": [FINDING], "missing": ""}
"""The answer of the second step's subagent, the researcher."""

EFFECT = {
    "section": "Section 2, grants",
    "row": "spending_subject_to_appropriation",
    "amounts": {"first": 67.0, "five": 426.0, "ten": 460.0},
    "method": "Assumes the amounts authorized are appropriated.",
}
"""The effect in `EFFECTS`."""

EFFECTS: dict[str, Any] = {"effects": [EFFECT]}
"""The answer of the third step's subagent, the analyst."""


PASSAGE = {
    "text": "Samples: 90,000",
    "context": "Enacted, 2026, in thousands of dollars.",
    "values": ["$90,000 thousand, appropriation for samples, 2026, enacted"],
}
"""The passage in `PAGE_ANSWER`."""

PAGE_ANSWER: dict[str, Any] = {
    "covers": "The agency's budget.",
    "passages": [PASSAGE],
    "links": [],
}
"""What the page reader answers the searcher with."""

LONG_PAGE = "A line of the budget.\n" * 5_000
"""A page longer than `deepagents` puts in a conversation by default (some
80,000 characters), which writes such a tool's answer to a file, and short
enough for the page reader to read whole."""

MODEL_NAME = "claude-sample-1"
"""The id of the model the subagents are asked to use."""

SEARCHER_MODEL_NAME = "claude-sample-searcher-1"
"""The id of the model the researcher's searcher is asked to use."""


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


def asking(subagent: str, question: str, call_id: str) -> AIMessageChunk:
    """A reply that hands this question to a subagent of its own."""
    args = {"description": question, "subagent_type": subagent}
    block = {"type": "tool_use", "name": "task", "id": call_id, "input": args, "index": 0}
    call = {"name": "task", "args": args, "id": call_id}
    return AIMessageChunk(content=[block], tool_calls=[call])


def fetching(url: str, call_id: str) -> AIMessageChunk:
    """A reply that fetches this page."""
    args = {"url": url}
    block = {"type": "tool_use", "name": "fetch_page", "id": call_id, "input": args, "index": 0}
    call = {"name": "fetch_page", "args": args, "id": call_id}
    return AIMessageChunk(content=[block], tool_calls=[call])


def read(url: str) -> str:
    """Stands in for the fetch: every page is this long one, which ends with its address."""
    return LONG_PAGE + url


@dataclass
class Noted:
    """Stands in for a run's context: what `note_fetch` keeps."""

    urls: list[str]
    """The URLs fetched, in the order they were asked for."""


@wrap_tool_call
def note_fetch(
    request: ToolCallRequest,
    handler: Callable[[ToolCallRequest], ToolMessage | Command[Any]],
) -> ToolMessage | Command[Any]:
    """Stands in for a caller's middleware: notes each URL fetched in the run's context, where that is a `Noted`."""
    match (request.tool_call["name"], request.runtime.context):
        case ("fetch_page", Noted() as noted):
            url = request.tool_call["args"]["url"]
            noted.urls.append(url)
        case _:
            pass
    return handler(request)


def sent(name: str, answer: BaseModel) -> str:
    """An answer as a later step is sent it: its JSON, in tags named for it."""
    written = answer.model_dump_json(indent=2)
    return f"<{name}>\n{written}\n</{name}>"


def predicted_by(
    monkeypatch: pytest.MonkeyPatch,
    model: FakeChatModel,
    searcher: FakeChatModel,
    context: object = None,
) -> AtAGlanceTable:
    """Have the graph's subagents, on the model, and the researcher's searcher, on its own, predict the table.

    The fakes stand in for `chat_model`, which must be asked for `MODEL_NAME`
    and `SEARCHER_MODEL_NAME`. The run's middleware is `note_fetch`, and its
    context the one given.
    """
    models = {MODEL_NAME: model, SEARCHER_MODEL_NAME: searcher}
    shared = Mock(side_effect=models.__getitem__)
    monkeypatch.setattr(graph_module, "chat_model", shared)
    fetch = StructuredTool.from_function(read, name="fetch_page", description="Fetch a page.")
    glance = predict_cost_estimate(
        BILL,
        VERSION,
        BILL_TEXT,
        MODEL_NAME,
        SEARCHER_MODEL_NAME,
        fetch,
        SEARCH,
        [note_fetch],
        context,
    )
    shared.assert_has_calls([call(MODEL_NAME), call(SEARCHER_MODEL_NAME)], any_order=True)
    return glance


def test_the_table_is_the_writer_s_answer(monkeypatch: pytest.MonkeyPatch):
    """Each step's subagent is run once, and the table is the last one's answer."""
    model = FakeChatModel(responses=answers(), requests=[])
    glance = predicted_by(monkeypatch, model, model)
    assert glance == sample_glance()
    assert len(model.requests) == 4


def test_each_step_is_sent_the_bill_its_version_and_the_answers_it_needs(monkeypatch: pytest.MonkeyPatch):
    """An answer goes on as the JSON of what its subagent answered, not as a model's copy."""
    model = FakeChatModel(responses=answers(), requests=[])
    predicted_by(monkeypatch, model, model)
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
    predicted_by(monkeypatch, model, model)
    after_reading = model.requests[1]
    assert BILL_TEXT in after_reading[-1].content


def test_a_later_step_has_the_bill_s_text_too(monkeypatch: pytest.MonkeyPatch):
    """Every subagent starts with the file, not only the first: here the analyst reads it."""
    legislation, research, effects, table = answers()
    replies = [legislation, research, reading("/bill.md", "call_1"), effects, table]
    model = FakeChatModel(responses=replies, requests=[])
    predicted_by(monkeypatch, model, model)
    after_reading = model.requests[3]
    assert BILL_TEXT in after_reading[-1].content


def test_the_researcher_hands_a_search_to_the_searcher(monkeypatch: pytest.MonkeyPatch):
    """The searcher, on its own model, is sent the researcher's question, and the researcher its answer as JSON."""
    question = "Find the program's appropriation for 2026."
    legislation, research, effects, table = answers()
    replies = [legislation, asking("searcher", question, "call_1"), research, effects, table]
    model = FakeChatModel(responses=replies, requests=[])
    found = reply(RESEARCH)
    searcher = FakeChatModel(responses=[found], requests=[])
    predicted_by(monkeypatch, model, searcher)
    [searching] = searcher.requests
    assert [message.content for message in searching[1:]] == [question]
    answered = Research.model_validate(RESEARCH)
    after_searching = model.requests[2]
    assert after_searching[-1].content == answered.model_dump_json()


def test_the_searcher_hands_a_page_to_the_page_reader(monkeypatch: pytest.MonkeyPatch):
    """The page reader is given all of a long page, and the searcher only its answer, as JSON."""
    url = "https://example.gov/budget"
    question = f"{url}: the program's appropriation for 2026."
    legislation, research, effects, table = answers()
    replies = [legislation, asking("searcher", "Find it.", "call_1"), research, effects, table]
    model = FakeChatModel(responses=replies, requests=[])
    handed_on = asking("page_reader", question, "call_2")
    fetch = fetching(url, "call_3")
    found = reply(PAGE_ANSWER)
    searched = reply(RESEARCH)
    searcher = FakeChatModel(responses=[handed_on, fetch, found, searched], requests=[])
    predicted_by(monkeypatch, model, searcher)
    _, started, after_fetching, after_reading = searcher.requests
    assert [message.content for message in started[1:]] == [question]
    assert after_fetching[-1].content == LONG_PAGE + url
    answered = PageAnswer.model_validate(PAGE_ANSWER)
    assert after_reading[-1].content == answered.model_dump_json()


def test_the_caller_s_middleware_is_around_every_fetch_with_the_run_s_context(monkeypatch: pytest.MonkeyPatch):
    """The reader's fetch, the researcher's and the page reader's each pass through it, and it is handed the context."""
    legislation, research, effects, table = answers()
    replies = [
        fetching("https://example.gov/law", "call_1"),
        legislation,
        fetching("https://example.gov/program", "call_2"),
        asking("searcher", "Find it.", "call_3"),
        research,
        effects,
        table,
    ]
    model = FakeChatModel(responses=replies, requests=[])
    handed_on = asking("page_reader", "https://example.gov/budget: the appropriation.", "call_4")
    fetch = fetching("https://example.gov/budget", "call_5")
    found = reply(PAGE_ANSWER)
    searched = reply(RESEARCH)
    searcher = FakeChatModel(responses=[handed_on, fetch, found, searched], requests=[])
    noted = Noted([])
    predicted_by(monkeypatch, model, searcher, noted)
    assert noted.urls == ["https://example.gov/law", "https://example.gov/program", "https://example.gov/budget"]


def test_a_subagent_s_refusal_fails_the_call(monkeypatch: pytest.MonkeyPatch):
    """A request Claude declined stops the run: the steps after it are not run."""
    model = FakeChatModel(responses=[refusal()], requests=[])
    with pytest.raises(ModelRefusalError):
        predicted_by(monkeypatch, model, model)
    assert len(model.requests) == 1


def test_an_answer_not_in_its_form_stops_the_run(monkeypatch: pytest.MonkeyPatch):
    """Research with no `missing` does not fit the researcher's form, and the analyst is not run."""
    incomplete = {"findings": [FINDING]}
    replies = [reply(LEGISLATION), reply(incomplete)]
    model = FakeChatModel(responses=replies, requests=[])
    with pytest.raises(StructuredOutputValidationError):
        predicted_by(monkeypatch, model, model)
    assert len(model.requests) == 2
