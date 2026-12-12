from pathlib import Path
from typing import Any

from deepagents import create_deep_agent  # pyright: ignore[reportUnknownVariableType]
from langchain.agents.structured_output import ProviderStrategy
from langchain_core.language_models import BaseChatModel
from langchain_core.tools import BaseTool
from langgraph.graph.state import CompiledStateGraph  # pyright: ignore[reportMissingTypeStubs]

from agent.models.research import Research

# The subagent's system prompt.
INSTRUCTIONS_PATH = Path(__file__).with_name("instructions.md")
INSTRUCTIONS = INSTRUCTIONS_PATH.read_text(encoding="utf-8")

# The subagent's name, which its runs have in a trace.
NAME = "researches_effects"


def researcher_sub_agent(
    model: BaseChatModel,
    fetch_tool: BaseTool,
    search_tool: dict[str, Any],
) -> CompiledStateGraph[Any, Any, Any, Any]:
    """The subagent of step two: it researches the potential effects.

    Args:
        model: The chat model it runs on.
        fetch_tool: The tool it reads web pages with (a `FetchPage` as a tool).
        search_tool: The tool it searches the web with: the definition of
            the API's web search, which Anthropic's servers run.

    Returns:
        The subagent, a deep agent named NAME, to run with `invoke`. Its
        answer (the run's `structured_response`) is a `Research`.
    """
    form = ProviderStrategy(Research)
    subagent: CompiledStateGraph[Any, Any, Any, Any] = create_deep_agent(
        model=model,
        tools=[fetch_tool, search_tool],
        system_prompt=INSTRUCTIONS,
        response_format=form,
        name=NAME,
    )
    return subagent
