from collections.abc import Sequence
from pathlib import Path
from typing import Any

from deepagents import create_deep_agent  # pyright: ignore[reportUnknownVariableType]
from langchain.agents.middleware import AgentMiddleware
from langchain.agents.structured_output import ProviderStrategy
from langchain_core.language_models import BaseChatModel
from langchain_core.tools import BaseTool
from langgraph.graph.state import CompiledStateGraph  # pyright: ignore[reportMissingTypeStubs]

from agent.subagents.step_1_reader.legislation import Legislation

INSTRUCTIONS_PATH = Path(__file__).with_name("instructions.md")
"""The file of the subagent's system prompt."""

INSTRUCTIONS = INSTRUCTIONS_PATH.read_text(encoding="utf-8")
"""The subagent's system prompt."""

NAME = "reader"
"""The subagent's name, which its runs have in a trace."""


def reader_sub_agent(
    model: BaseChatModel,
    fetch_tool: BaseTool,
    fetch_middleware: Sequence[AgentMiddleware[Any, Any, Any]],
) -> CompiledStateGraph[Any, Any, Any, Any]:
    """The subagent of step one: it understands the legislative language.

    Args:
        model: The chat model it runs on.
        fetch_tool: The tool it fetches web pages with, its only way to the
            web: it has no search. The bill's text it reads from the run's
            files, not the web.
        fetch_middleware: Its middleware, the first outermost: what the
            caller wants done around each fetch.

    Returns:
        The subagent, a deep agent named NAME, to run with `invoke`. Its
        answer (the run's `structured_response`) is a `Legislation`.
    """
    form = ProviderStrategy(Legislation)
    subagent: CompiledStateGraph[Any, Any, Any, Any] = create_deep_agent(
        model=model,
        tools=[fetch_tool],
        system_prompt=INSTRUCTIONS,
        middleware=fetch_middleware,
        response_format=form,
        name=NAME,
    )
    return subagent
