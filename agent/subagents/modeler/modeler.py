from collections.abc import Sequence
from pathlib import Path
from typing import Any

from deepagents import FilesystemMiddleware, SubAgent
from langchain.agents.middleware import AgentMiddleware, ModelCallLimitMiddleware
from langchain.agents.structured_output import ProviderStrategy
from langchain_core.tools import BaseTool

from agent.models.proposal import CATEGORIES, Proposal
from agent.resume_paused_turn import ResumePausedTurn
from agent.search_tools import search_tools

# The subagent's system prompt, which is also the propose call's: the file
# has the categories still to be filled in.
INSTRUCTIONS_PATH = Path(__file__).with_name("instructions.md")
INSTRUCTIONS_TEMPLATE = INSTRUCTIONS_PATH.read_text(encoding="utf-8")
CATEGORY_TEXT = ", ".join(CATEGORIES)
INSTRUCTIONS = INSTRUCTIONS_TEMPLATE.format(categories=CATEGORY_TEXT)

DESCRIPTION = """\
Builds the model for a question: decides whether a formula can answer it and, \
if one can, answers with the formula (name, expression, unit), its variables \
(name, description and unit each) and why it has this form. Give it the \
person's question, word for word: it sees nothing else of this conversation.\
"""

# The subagent's name, which the agent calls it by (see the agent's
# instructions.md) and its answer is found by.
NAME = "builds_model"

# How many API requests the modeler may make, not counting resumed ones.
REQUESTS = 8

# How many searches one of its API requests may make.
SEARCHES = 4


def modeler(blocked_domains: Sequence[str], fetch_tool: BaseTool | None) -> SubAgent:
    """The subagent the agent has build the model for a question.

    Args:
        blocked_domains: Sites it may neither search nor fetch (see
            `search_tools`). Empty: none.
        fetch_tool: A tool to fetch pages with in place of the API's (see
            `search_tools`). None: the API's.

    Returns:
        The subagent, named NAME, for `create_deep_agent`. Its answer is
        a `Proposal`.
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
        response_format=ProviderStrategy(Proposal),
    )
