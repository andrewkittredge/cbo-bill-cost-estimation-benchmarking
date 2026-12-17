import logging
import tempfile
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import requests
from langchain_core.language_models import BaseChatModel
from markitdown import MarkItDown, MarkItDownException
from requests_cache import NEVER_EXPIRE, CachedSession

from leak_resistant_web_fetch.may_fetch import may_fetch
from leak_resistant_web_fetch.page import Page
from leak_resistant_web_fetch.page_leak import page_leak

log = logging.getLogger(__name__)

# Turns what a request brought (HTML, a PDF, a spreadsheet) into Markdown.
CONVERTER = MarkItDown(enable_plugins=False)

# Sent with every request: some sites refuse the requests library's own
# User-Agent.
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; research-fetch/1.0)"}

# How long a site has to answer, in seconds.
TIMEOUT = 30

# Every page a site answered with is kept in this file, in the machine's
# temporary folder, and not requested again: a run repeated reads the same
# pages, so its requests to Claude are the same too, and can be answered from a
# cache of replies. A failed request is not kept. Delete the file for fresh
# pages.
CACHE_FOLDER = Path(tempfile.gettempdir())
CACHE_PATH = CACHE_FOLDER / "leak-resistant-web-fetch-pages.sqlite"
SESSION = CachedSession(CACHE_PATH, expire_after=NEVER_EXPIRE)

# How much of a page Claude gets, in characters: some 600,000 tokens, which
# leaves room in a context window of a million, and more than the longest
# budget documents have (1.4 million characters). The judge reads the same
# text, so nothing reaches Claude unjudged.
MAX_CHARS = 1_500_000

# The name, description and arguments of the tool a `FetchPage` is given to
# Claude as (`StructuredTool.from_function`). The arguments are a JSON schema:
# LangChain cannot read them off a callable object's signature.
TOOL_NAME = "leak_resistant_web_fetch"
TOOL_DESCRIPTION = """\
Fetches the web page or document (HTML, PDF) at a URL and returns its text \
as Markdown. Give the full URL, with https://."""
TOOL_ARGS: dict[str, Any] = {
    "type": "object",
    "properties": {"url": {"type": "string", "description": "The page's URL."}},
    "required": ["url"],
}

BLOCKED_TEXT = "This page is blocked. Use other sources."

WITHHELD_TEXT = """\
This page is withheld: it reports the Congressional Budget Office's estimate \
of the bill. Estimate the figure from other sources."""


@dataclass
class FetchPage:
    """Fetches a web page for a subagent, unless it gives the answer away.

    The subagent's only web tool: the request is made from this machine, so
    what Claude reads can be checked first. A page of a blocked site is not
    requested, and a page that the judge finds to report CBO's estimate of
    the bill (see `page_leak`) is withheld.
    """

    # The bill the agent is estimating, its number and title.
    bill: str
    # The sites that may not be fetched (see `may_fetch`).
    blocked_domains: Sequence[str]
    # The chat model that reads every page fetched and says whether it gives
    # the answer away: the caller's, signed in as the caller chooses.
    judge: BaseChatModel
    # Every page asked for that a site answered with, or that was refused, in
    # the order the answers came: the record of what the run read.
    pages: list[Page] = field(default_factory=list[Page])

    def __call__(self, url: str) -> str:
        """Fetch a page and return its text, or say why it can't be read.

        The page is added to `pages`: of kind 'fetched' for one Claude may
        read, 'blocked' or 'withheld' for one it may not. A fetch that
        failed adds none.

        Args:
            url: The page's URL.

        Returns:
            What Claude is told: the page's text as Markdown, that it is
            blocked or withheld, or why the fetch failed.
        """
        if not may_fetch(url, self.blocked_domains):
            log.info("fetch blocked: %s", url)
            blocked = Page(url, "", "blocked")
            self.pages.append(blocked)
            return BLOCKED_TEXT
        try:
            response = SESSION.get(url, headers=HEADERS, timeout=TIMEOUT)
            response.raise_for_status()
        except requests.RequestException as error:
            log.info("fetch failed: %s: %s", url, error)
            return f"The fetch failed: {error}"
        if not may_fetch(response.url, self.blocked_domains):
            log.info("fetch blocked: %s, which led to %s", url, response.url)
            blocked = Page(url, "", "blocked")
            self.pages.append(blocked)
            return BLOCKED_TEXT
        try:
            converted = CONVERTER.convert_response(response)
        except MarkItDownException as error:
            log.info("fetch failed: %s: %s", url, error)
            return f"The page could not be read: {error}"
        text = converted.text_content[:MAX_CHARS]
        title = converted.title or ""
        leak = page_leak(self.judge, self.bill, url, text)
        if leak.reports_estimate:
            log.info("fetch withheld: %s: %s", url, leak.reason)
            withheld = Page(url, title, "withheld")
            self.pages.append(withheld)
            return WITHHELD_TEXT
        page = Page(url, title, "fetched")
        self.pages.append(page)
        return text
