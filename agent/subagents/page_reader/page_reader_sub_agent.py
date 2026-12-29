from collections.abc import Sequence
from pathlib import Path
from typing import Any

from deepagents import FilesystemMiddleware, SubAgent
from langchain.agents.middleware import AgentMiddleware
from langchain.agents.structured_output import ProviderStrategy
from langchain_core.language_models import BaseChatModel
from langchain_core.tools import BaseTool

from agent.subagents.page_reader.page_answer import PageAnswer
from agent.subagents.page_reader.read_in_parts import read_in_parts

INSTRUCTIONS_PATH = Path(__file__).with_name("instructions.md")
"""The file of the subagent's system prompt."""

INSTRUCTIONS = INSTRUCTIONS_PATH.read_text(encoding="utf-8")
"""The subagent's system prompt."""

NAME = "page_reader"
"""The subagent's name: the searcher names it in a `task` call, and its runs
have it in a trace."""

DESCRIPTION = """\
Fetches one web page or document (HTML, PDF), reads all of it, however long, \
and answers with the passages that bear on your question, word for word, each \
with its context and the values it gives (the figure, its unit, what it is of \
and the year), the links in the page likely to lead to the answer, and what \
the page covers. No passages means \
the page does not have it, or could not be read. Send it the page's full URL \
and one question: the figure or fact, the program and agency it is of, and \
the years. It knows only what you send it."""
"""What the searcher's `task` tool says of the subagent, so the searcher knows
what to send it."""


def page_reader_sub_agent(
    model: BaseChatModel,
    fetch_tool: BaseTool,
    fetch_middleware: Sequence[AgentMiddleware[Any, Any, Any]],
) -> SubAgent:
    """The subagent the searcher hands each page it wants read to.

    Args:
        model: The chat model it runs on.
        fetch_tool: The tool it fetches the page with.
        fetch_middleware: Its middleware after its own, the first outermost:
            what the caller wants done around each fetch.

    Returns:
        The subagent's spec, one of the searcher's `subagents`. A run of it
        starts on the URL and the question the searcher sends with its `task`
        tool, and its answer is a `PageAnswer`, which the searcher is sent as
        JSON.
    """
    # A deep agent is otherwise given a long page as a file, to search and
    # read in parts. This one is to read all of it, so it is given the page
    # itself. `read_file` is the fewest file tools the middleware allows.
    # `read_in_parts` then has a long page read a part at a time.
    page_middleware: list[AgentMiddleware[Any, Any, Any]] = [
        FilesystemMiddleware(tools=["read_file"], tool_token_limit_before_evict=None),
        read_in_parts,
        *fetch_middleware,
    ]
    form = ProviderStrategy(PageAnswer)
    subagent: SubAgent = {
        "name": NAME,
        "description": DESCRIPTION,
        "system_prompt": INSTRUCTIONS,
        "model": model,
        "tools": [fetch_tool],
        "middleware": page_middleware,
        "response_format": form,
    }
    return subagent
