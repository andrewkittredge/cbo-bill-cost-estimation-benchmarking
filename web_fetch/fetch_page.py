import logging
import tempfile
from pathlib import Path

import requests
from langchain_core.tools import tool
from markitdown import MarkItDown, MarkItDownException
from requests_cache import NEVER_EXPIRE, CachedSession

from web_fetch.fetched_page import FetchedPage

log = logging.getLogger(__name__)

CONVERTER = MarkItDown(enable_plugins=False)
"""Turns what a request brought (HTML, a PDF, a spreadsheet) into Markdown."""

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; research-fetch/1.0)"}
"""Sent with every request: some sites refuse the requests library's own
User-Agent."""

TIMEOUT = 30
"""How long a site has to answer, in seconds."""

CACHE_FOLDER = Path(tempfile.gettempdir())
"""The machine's temporary folder."""

CACHE_PATH = CACHE_FOLDER / "web-fetch-pages.sqlite"
"""The file that keeps every page a site answered with, so that none is
requested again: a run repeated reads the same pages, so its requests to Claude
are the same too, and can be answered from a cache of replies. A failed request
is not kept. Delete the file for fresh pages."""

SESSION = CachedSession(CACHE_PATH, expire_after=NEVER_EXPIRE)
"""Makes the requests, and answers one made before from the file
`CACHE_PATH`."""

MAX_CHARS = 1_500_000
"""How much of a page Claude gets, in characters: some 600,000 tokens."""

TOOL_DESCRIPTION = """\
Fetches the web page or document (HTML, PDF) at a URL and returns its text \
as Markdown. Give the full URL, with https://."""
"""What Claude is told of the tool. The tool's name is the function's, and its
argument is read off the function too, with the docstring's account of it."""


@tool(description=TOOL_DESCRIPTION, parse_docstring=True, response_format="content_and_artifact")
def fetch_page(url: str) -> tuple[str, FetchedPage | None]:
    """Fetch a page and return its text, or say why it can't be read.

    A tool, to give an agent as it is. The request is made from this machine.

    Args:
        url: The page's URL.

    Returns:
        What Claude is told (the content of the tool's message), and what goes
        with it unseen by Claude (the message's `artifact`): the page's text
        as Markdown, up to MAX_CHARS of it, with where the request ended and
        the page's title, or why the fetch failed, with None.
    """
    try:
        response = SESSION.get(url, headers=HEADERS, timeout=TIMEOUT)
        response.raise_for_status()
    except requests.RequestException as error:
        log.info("fetch failed: %s: %s", url, error)
        return f"The fetch failed: {error}", None
    try:
        converted = CONVERTER.convert_response(response)
    except MarkItDownException as error:
        log.info("fetch failed: %s: %s", url, error)
        return f"The page could not be read: {error}", None
    text = converted.text_content[:MAX_CHARS]
    title = converted.title or ""
    fetched = FetchedPage(response.url, title)
    return text, fetched
