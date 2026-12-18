from collections.abc import Sequence
from pathlib import Path
from typing import Any

from deepagents import (
    CompiledSubAgent,
    create_deep_agent,  # pyright: ignore[reportUnknownVariableType]
)
from langchain.agents.middleware import AgentMiddleware
from langchain.agents.structured_output import ProviderStrategy
from langchain_core.language_models import BaseChatModel
from langchain_core.tools import BaseTool
from langgraph.graph.state import CompiledStateGraph  # pyright: ignore[reportMissingTypeStubs]

from agent.models.research import Research
from agent.subagents.page_reader.page_reader_sub_agent import page_reader_sub_agent

INSTRUCTIONS_PATH = Path(__file__).with_name("instructions.md")
"""The file of the subagent's system prompt."""

INSTRUCTIONS = INSTRUCTIONS_PATH.read_text(encoding="utf-8")
"""The subagent's system prompt."""

NAME = "searcher"
"""The subagent's name: the researcher names it in a `task` call, and its runs
have it in a trace."""

DESCRIPTION = """\
Searches the web for one thing the research needs and reads the pages it \
finds. Send it one question: the provision's section, what to find (a \
figure, a fact, where an agency publishes its data) and the years it is \
for. It answers with what it read, each finding with the URL of the page it \
read it on, and what it did not find."""
"""What the researcher's `task` tool says of the subagent, so the researcher
knows what to send it."""


def searcher_sub_agent(
    model: BaseChatModel,
    fetch_tool: BaseTool,
    search_tool: dict[str, Any],
    fetch_middleware: Sequence[AgentMiddleware[Any, Any, Any]],
) -> CompiledSubAgent:
    """The subagent the researcher hands its web searches to.

    It does not fetch a page itself: it hands each to its own subagent, the
    page reader, with its `task` tool. A subagent that has one of its own is
    a deep agent already built, not a `SubAgent`, which cannot have any.

    Args:
        model: The chat model it and the page reader run on.
        fetch_tool: The tool the page reader fetches a page with.
        search_tool: The tool it searches the web with: the definition of
            the API's web search, which Anthropic's servers run.
        fetch_middleware: The page reader's middleware, not its own: it has
            no fetch tool, and middleware does not see the API's web search.

    Returns:
        The subagent, one of the researcher's `subagents`. A run of it
        starts on the question the researcher sends with its `task` tool,
        and its answer is a `Research`, which the researcher is sent as JSON.
    """
    page_reader = page_reader_sub_agent(model, fetch_tool, fetch_middleware)
    form = ProviderStrategy(Research)
    agent: CompiledStateGraph[Any, Any, Any, Any] = create_deep_agent(
        model=model,
        tools=[search_tool],
        system_prompt=INSTRUCTIONS,
        subagents=[page_reader],
        response_format=form,
        name=NAME,
    )
    return CompiledSubAgent(name=NAME, description=DESCRIPTION, runnable=agent)
