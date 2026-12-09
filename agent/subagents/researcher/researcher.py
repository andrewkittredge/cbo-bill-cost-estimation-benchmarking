from collections.abc import Sequence
from pathlib import Path
from typing import Any

from deepagents import FilesystemMiddleware, SubAgent
from langchain.agents.middleware import AgentMiddleware, ModelCallLimitMiddleware
from langchain.agents.structured_output import ProviderStrategy
from langchain_core.tools import BaseTool

from agent.models.term_record import TermRecord
from agent.resume_paused_turn import ResumePausedTurn
from agent.search_tools import search_tools

# The subagent's system prompt, which is also the research call's.
INSTRUCTIONS_PATH = Path(__file__).with_name("instructions.md")
INSTRUCTIONS = INSTRUCTIONS_PATH.read_text(encoding="utf-8")

DESCRIPTION = """\
Finds the real-world value of one variable of the model on the web, and \
answers with its record: value, unit, source and note, or, if the value is \
computed from several figures, its expression and parts. Ask it for one \
variable at a time, giving the variable's name, description and unit, the \
model's question and its formula: it sees nothing else of this conversation.\
"""

# The subagent's name, which the agent calls it by (see the agent's
# instructions.md) and its answers are found by.
NAME = "researches_value"

# How many API requests the researcher may make for one variable, not
# counting resumed ones.
REQUESTS = 8

# How many searches one of its API requests may make.
SEARCHES = 6


def researcher(blocked_domains: Sequence[str], fetch_tool: BaseTool | None) -> SubAgent:
    """The subagent the agent hands one variable of the model to.

    Args:
        blocked_domains: Sites it may neither search nor fetch (see
            `search_tools`). Empty: none.
        fetch_tool: A tool to fetch pages with in place of the API's (see
            `search_tools`). None: the API's.

    Returns:
        The subagent, named NAME, for `create_deep_agent`. Its answer
        is a `TermRecord`.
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
        response_format=ProviderStrategy(TermRecord),
    )
