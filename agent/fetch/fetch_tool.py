from typing import Any

from langchain_core.tools import BaseTool, StructuredTool

from agent.fetch.fetch_page import FetchPage

# The tool's name, which the steps of a run know a fetch by.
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


def fetch_tool(fetch: FetchPage) -> BaseTool:
    """The web_fetch tool, which the caller runs itself and which withholds pages that give the answer away.

    It is the subagent's only way to the web: there is no search tool.

    Args:
        fetch: What fetches a page, and keeps the record of the pages asked
            for (see `FetchPage`).

    Returns:
        The tool, to pass to `build_deep_agent` as its `fetch_tool`. It takes a `url`.
    """
    return StructuredTool.from_function(
        func=fetch,
        name=NAME,
        description=DESCRIPTION,
        args_schema=ARGS,
    )
