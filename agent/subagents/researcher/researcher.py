from collections.abc import Sequence
from pathlib import Path
from typing import Any

from deepagents import FilesystemMiddleware, SubAgent
from langchain.agents.middleware import AgentMiddleware, ModelCallLimitMiddleware
from langchain.agents.structured_output import ProviderStrategy
from langchain_core.tools import BaseTool

from agent.models.line_item import LineItem
from agent.resume_paused_turn import ResumePausedTurn
from agent.search_tools import search_tools

# The subagent's system prompt.
INSTRUCTIONS_PATH = Path(__file__).with_name("instructions.md")
INSTRUCTIONS = INSTRUCTIONS_PATH.read_text(encoding="utf-8")

DESCRIPTION = """\
Estimates one component of a cost estimate from the bill's text and data on \
the web, and answers with its line item: budget authority and outlays (or \
revenues) for each fiscal year, the basis of the estimate and the inputs it \
rests on. Ask it for one component at a time, giving the component's name, \
title, category and description, and the estimate's bill, version, first \
year and assumptions: it sees nothing else of this conversation.\
"""

# The subagent's name, which the agent calls it by (see the agent's
# instructions.md) and its answers are found by.
NAME = "estimates_component"

# How many API requests the researcher may make for one component, not
# counting resumed ones.
REQUESTS = 8

# How many searches one of its API requests may make.
SEARCHES = 6


def researcher(blocked_domains: Sequence[str], fetch_tool: BaseTool | None) -> SubAgent:
    """The subagent the agent hands one component of the estimate to.

    Args:
        blocked_domains: Sites it may neither search nor fetch (see
            `search_tools`). Empty: none.
        fetch_tool: A tool to fetch pages with in place of the API's (see
            `search_tools`). None: the API's.

    Returns:
        The subagent, named NAME, for `create_deep_agent`. Its answer
        is a `LineItem`.
    """
    web_tools = search_tools(SEARCHES, blocked_domains, fetch_tool)
    limit = ModelCallLimitMiddleware(run_limit=REQUESTS)
    resume = ResumePausedTurn()
    files = FilesystemMiddleware(tools=["read_file"])
    middleware: list[AgentMiddleware[Any, Any, Any]] = [limit, resume, files]
    return SubAgent(
        name=NAME,
        description=DESCRIPTION,
        system_prompt=INSTRUCTIONS,
        tools=web_tools,
        middleware=middleware,
        response_format=ProviderStrategy(LineItem),
    )
