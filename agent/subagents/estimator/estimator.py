from collections.abc import Sequence
from pathlib import Path
from typing import Any

from deepagents import FilesystemMiddleware, SubAgent
from langchain.agents.middleware import AgentMiddleware, ModelCallLimitMiddleware
from langchain.agents.structured_output import ProviderStrategy
from langchain_core.tools import BaseTool

from agent.middleware.resume_paused_turn import ResumePausedTurn
from agent.models.at_a_glance_table import AtAGlanceTable
from agent.tools.search_tools import search_tools

# The subagent's system prompt.
INSTRUCTIONS_PATH = Path(__file__).with_name("instructions.md")
INSTRUCTIONS = INSTRUCTIONS_PATH.read_text(encoding="utf-8")

DESCRIPTION = """\
Predicts the At a Glance table of CBO's cost estimate of a bill, from the \
bill's text and data on the web: direct spending, revenues and spending \
subject to appropriation, each over the first fiscal year, the first five \
and the first ten, with the basis of the figures. Give it the person's \
request, word for word: it sees nothing else of this conversation.\
"""

# The subagent's name, which the agent calls it by (see the agent's
# instructions.md) and its answer is found by.
NAME = "estimates_bill"

# How many API requests the estimator may make, not counting resumed ones.
REQUESTS = 12

# How many searches one of its API requests may make.
SEARCHES = 6


def estimator(blocked_domains: Sequence[str], fetch_tool: BaseTool | None) -> SubAgent:
    """The subagent that predicts the At a Glance table.

    Args:
        blocked_domains: Sites it may neither search nor fetch (see
            `search_tools`). Empty: none.
        fetch_tool: A tool to fetch pages with in place of the API's (see
            `search_tools`). None: the API's.

    Returns:
        The subagent, named NAME, for `create_deep_agent`. Its answer is
        an `AtAGlanceTable`.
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
        response_format=ProviderStrategy(AtAGlanceTable),
    )
