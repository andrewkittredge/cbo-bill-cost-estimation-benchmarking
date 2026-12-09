import json
from collections.abc import Sequence
from typing import Any

from langchain_core.messages import AIMessage, BaseMessage, ToolMessage


def subagent_answers(messages: Sequence[BaseMessage], subagent: str) -> list[dict[str, Any]]:
    """What one of a deep agent's subagents answered, read from the agent's messages.

    A subagent with an answer form answers its `task` call with that answer
    as JSON, so the answers need not be retyped by the agent to be read.

    Args:
        messages: The agent's messages when its run ended.
        subagent: The subagent's name, as the `task` calls give it.

    Returns:
        The fields of each answer that subagent gave, in the order of the
        answers.
    """
    calls: set[str] = set()
    answers: list[dict[str, Any]] = []
    for message in messages:
        if isinstance(message, AIMessage):
            for call in message.tool_calls:
                if call["name"] == "task" and call["id"] and call["args"]["subagent_type"] == subagent:
                    calls.add(call["id"])
        if isinstance(message, ToolMessage) and message.tool_call_id in calls:
            fields = json.loads(message.text)
            answers.append(fields)
    return answers
