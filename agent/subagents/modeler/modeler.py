from collections.abc import Sequence
from pathlib import Path
from typing import Any

from deepagents import FilesystemMiddleware, SubAgent
from langchain.agents.middleware import AgentMiddleware, ModelCallLimitMiddleware
from langchain.agents.structured_output import ProviderStrategy
from langchain_core.tools import BaseTool

from agent.models.outline import Outline
from agent.resume_paused_turn import ResumePausedTurn
from agent.search_tools import search_tools

# The subagent's system prompt.
INSTRUCTIONS_PATH = Path(__file__).with_name("instructions.md")
INSTRUCTIONS = INSTRUCTIONS_PATH.read_text(encoding="utf-8")

DESCRIPTION = """\
Outlines a cost estimate of a bill: reads the bill and answers with what it \
would do, the assumptions the estimate rests on and its components, the \
effects on the budget that each get their own figures (name, title, category \
and description each). Give it the person's request, word for word: it sees \
nothing else of this conversation.\
"""

# The subagent's name, which the agent calls it by (see the agent's
# instructions.md) and its answer is found by.
NAME = "outlines_estimate"

# How many API requests the modeler may make, not counting resumed ones.
REQUESTS = 8

# How many searches one of its API requests may make.
SEARCHES = 4


def modeler(blocked_domains: Sequence[str], fetch_tool: BaseTool | None) -> SubAgent:
    """The subagent the agent has outline the estimate of a bill.

    Args:
        blocked_domains: Sites it may neither search nor fetch (see
            `search_tools`). Empty: none.
        fetch_tool: A tool to fetch pages with in place of the API's (see
            `search_tools`). None: the API's.

    Returns:
        The subagent, named NAME, for `create_deep_agent`. Its answer is
        an `Outline`.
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
        response_format=ProviderStrategy(Outline),
    )
