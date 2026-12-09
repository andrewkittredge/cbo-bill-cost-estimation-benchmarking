from typing import Any

import pytest
from langchain.agents import create_agent
from langchain.agents.structured_output import ProviderStrategy
from langchain_core.messages import AIMessage, HumanMessage

from agent.llm_error import LLMError
from agent.resume_paused_turn import ResumePausedTurn
from server.llm.run_agent import run_agent
from tests.fake_chat_model import FakeChatModel

ANSWER = {"type": "object", "title": "answer", "properties": {"value": {"type": "number"}}}


def reply(text: str, stop_reason: str) -> AIMessage:
    """A reply of one text block that stopped for this reason."""
    block = {"type": "text", "text": text, "index": 0}
    return AIMessage(content=[block], response_metadata={"stop_reason": stop_reason})


def answer_of(model: FakeChatModel) -> Any:
    """Run an agent on the model to its answer."""
    agent = create_agent(
        model, response_format=ProviderStrategy(ANSWER), middleware=[ResumePausedTurn()]
    )
    question = HumanMessage("What is the value?")
    steps = run_agent(agent, [question], "test")
    try:
        while True:
            next(steps)
    except StopIteration as stopped:
        return stopped.value.answer


def test_a_paused_reply_is_sent_back_and_resumed():
    """The second request carries the paused reply, and its answer is the agent's."""
    paused = reply("", "pause_turn")
    finished = reply('{"value": 3}', "end_turn")
    model = FakeChatModel(responses=[paused, finished], requests=[])
    assert answer_of(model) == {"value": 3}
    first, second = model.requests
    assert len(second) == len(first) + 1
    assert second[-1].response_metadata["stop_reason"] == "pause_turn"


def test_a_refusal_is_an_llm_error():
    """A reply Claude declined to finish is not read as an answer."""
    refused = reply("", "refusal")
    model = FakeChatModel(responses=[refused], requests=[])
    with pytest.raises(LLMError, match="declined"):
        answer_of(model)
