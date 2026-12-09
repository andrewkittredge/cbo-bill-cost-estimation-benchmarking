from collections.abc import Sequence
from typing import Any

from langchain_core.tools import BaseTool, StructuredTool

from agent.fetch.fetch_page import FetchPage

# The name of the API's tool this one replaces, which the subagents'
# instructions and the steps of a run know a fetch by.
NAME = "web_fetch"

DESCRIPTION = """\
Fetches the web page or document (HTML, PDF) at a URL and returns its text \
as Markdown. Give the full URL, with https://."""

# What the tool takes, as a JSON schema: LangChain cannot read it off a
# callable object's signature.
ARGS: dict[str, Any] = {
    "type": "object",
    "properties": {"url": {"type": "string", "description": "The page's URL."}},
    "required": ["url"],
}


def fetch_tool(question: str, blocked_domains: Sequence[str]) -> BaseTool:
    """A web_fetch tool the app runs itself, which withholds pages that give the answer away.

    The CBO eval passes it to the agent in place of the API's web_fetch (see
    `FetchPage`).

    Args:
        question: The question the agent is answering, which names the bill.
        blocked_domains: The sites it may not fetch (see `may_fetch`).

    Returns:
        The tool, to pass to `build_deep_agent` as its `fetch_tool`. It takes a `url`.
    """
    fetch = FetchPage(question, blocked_domains)
    return StructuredTool.from_function(
        func=fetch,
        name=NAME,
        description=DESCRIPTION,
        args_schema=ARGS,
        response_format="content_and_artifact",
    )
