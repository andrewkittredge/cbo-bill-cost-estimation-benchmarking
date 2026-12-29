from collections.abc import Sequence
from pathlib import Path
from typing import Any

from deepagents import create_deep_agent  # pyright: ignore[reportUnknownVariableType]
from langchain.agents.middleware import AgentMiddleware
from langchain.agents.structured_output import ProviderStrategy
from langchain_core.language_models import BaseChatModel
from langchain_core.tools import BaseTool
from langgraph.graph.state import CompiledStateGraph  # pyright: ignore[reportMissingTypeStubs]

from agent.models.research import Research
from agent.subagents.searcher.searcher_sub_agent import (
    searcher_sub_agent,
)

INSTRUCTIONS_PATH = Path(__file__).with_name("instructions.md")
"""The file of the subagent's system prompt."""

INSTRUCTIONS = INSTRUCTIONS_PATH.read_text(encoding="utf-8")
"""The subagent's system prompt."""

NAME = "researcher"
"""The subagent's name, which its runs have in a trace."""


def researcher_sub_agent(
    model: BaseChatModel,
    searcher_model: BaseChatModel,
    fetch_tool: BaseTool,
    search_tool: dict[str, Any],
    fetch_middleware: Sequence[AgentMiddleware[Any, Any, Any]],
) -> CompiledStateGraph[Any, Any, Any, Any]:
    """The subagent of step two: it researches the potential effects.

    It does not search the web itself: it hands each search to its own
    subagent, the searcher, with its `task` tool.

    Args:
        model: The chat model it runs on.
        searcher_model: The chat model the searcher and its page reader run
            on.
        fetch_tool: The tool it and the searcher's page reader fetch web
            pages with.
        search_tool: The tool the searcher searches the web with: the
            definition of the API's web search, which Anthropic's servers
            run.
        fetch_middleware: Its middleware and the page reader's, the first
            outermost: what the caller wants done around each fetch.

    Returns:
        The subagent, a deep agent named NAME, to run with `invoke`. Its
        answer (the run's `structured_response`) is a `Research`.
    """
    searcher = searcher_sub_agent(searcher_model, fetch_tool, search_tool, fetch_middleware)
    form = ProviderStrategy(Research)
    subagent: CompiledStateGraph[Any, Any, Any, Any] = create_deep_agent(
        model=model,
        tools=[fetch_tool],
        system_prompt=INSTRUCTIONS,
        middleware=fetch_middleware,
        subagents=[searcher],
        response_format=form,
        name=NAME,
    )
    return subagent
