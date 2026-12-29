from pathlib import Path
from typing import Any

from deepagents import create_deep_agent  # pyright: ignore[reportUnknownVariableType]
from langchain.agents.structured_output import ProviderStrategy
from langchain_core.language_models import BaseChatModel
from langgraph.graph.state import CompiledStateGraph  # pyright: ignore[reportMissingTypeStubs]

from agent.subagents.step_4_writer.at_a_glance_table import AtAGlanceTable

INSTRUCTIONS_PATH = Path(__file__).with_name("instructions.md")
"""The file of the subagent's system prompt."""

INSTRUCTIONS = INSTRUCTIONS_PATH.read_text(encoding="utf-8")
"""The subagent's system prompt."""

NAME = "writer"
"""The subagent's name, which its runs have in a trace."""


def writer_sub_agent(model: BaseChatModel) -> CompiledStateGraph[Any, Any, Any, Any]:
    """The subagent of step four: it communicates the results.

    It has no way to the web: it is given no tool but the file tools.

    Args:
        model: The chat model it runs on.

    Returns:
        The subagent, a deep agent named NAME, to run with `invoke`. Its
        answer (the run's `structured_response`) is an `AtAGlanceTable`.
    """
    form = ProviderStrategy(AtAGlanceTable)
    subagent: CompiledStateGraph[Any, Any, Any, Any] = create_deep_agent(
        model=model,
        system_prompt=INSTRUCTIONS,
        response_format=form,
        name=NAME,
    )
    return subagent
