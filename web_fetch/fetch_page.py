from diskcache import Lock  # pyright: ignore[reportMissingTypeStubs]
from langchain_core.tools import tool

from web_fetch.fetched_page import FetchedPage
from web_fetch.page_markdown import MARKDOWN, page_markdown

MAX_CHARS = 1_500_000
"""How much of a page Claude gets, in characters: some 600,000 tokens."""

LOCK_SECONDS = 300
"""How long a URL stays locked if the fetch that locked it never ends, in
seconds: a run killed while it converts a page leaves the URL locked, and the
next run would otherwise wait for it for good. A conversion that takes longer
is only made again by whoever was waiting."""

TOOL_DESCRIPTION = """\
Fetches the web page or document (HTML, PDF) at a URL and returns its text \
as Markdown. Give the full URL, with https://."""
"""What Claude is told of the tool. The tool's name is the function's, and its
argument is read off the function too, with the docstring's account of it."""


@tool(description=TOOL_DESCRIPTION, parse_docstring=True, response_format="content_and_artifact")
def fetch_page(url: str) -> tuple[str, FetchedPage]:
    """Fetch a page and return its text.

    A tool for an agent. The request is made from this machine. A fetch that
    fails raises: LangSmith then records the call as failed, and the agent's
    run ends unless middleware around the tool tells Claude of the failure
    instead (LangChain's `ToolErrorMiddleware`, with `fetch_failure`).

    A URL is fetched and converted once (`page_markdown`). Calls for the same
    URL at the same time, from this process or another, take turns: the first
    fetches the page, and the others wait and are answered with what it kept.

    Args:
        url: The page's URL.

    Returns:
        What Claude is told (the content of the tool's message), and what goes
        with it unseen by Claude (the message's `artifact`): the page's text
        as Markdown, up to MAX_CHARS of it, with where the request ended and
        the page's title.

    Raises:
        requests.RequestException: If the request fails, or the site answers
            it with an error.
        markitdown.MarkItDownException: If what the site answered with cannot
            be turned into Markdown: a PDF over markitdown's limits, say.
    """
    fetching = Lock(MARKDOWN, url, expire=LOCK_SECONDS)
    with fetching:
        markdown, fetched = page_markdown(url)
    text = markdown[:MAX_CHARS]
    return text, fetched
