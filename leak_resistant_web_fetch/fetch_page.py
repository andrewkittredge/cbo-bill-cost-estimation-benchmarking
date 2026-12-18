import logging
import tempfile
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path

import requests
from langchain_core.language_models import BaseChatModel
from markitdown import MarkItDown, MarkItDownException
from requests_cache import NEVER_EXPIRE, CachedSession

from leak_resistant_web_fetch.block_url import block_url
from leak_resistant_web_fetch.page import Page
from leak_resistant_web_fetch.page_leak import page_leak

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

CACHE_PATH = CACHE_FOLDER / "leak-resistant-web-fetch-pages.sqlite"
"""The file that keeps every page a site answered with, so that none is
requested again: a run repeated reads the same pages, so its requests to Claude
are the same too, and can be answered from a cache of replies. A failed request
is not kept. Delete the file for fresh pages."""

SESSION = CachedSession(CACHE_PATH, expire_after=NEVER_EXPIRE)
"""Makes the requests, and answers one made before from the file
`CACHE_PATH`."""

MAX_CHARS = 1_500_000
"""How much of a page Claude gets, in characters: some 600,000 tokens. The
judge reads the same text, in parts (see `page_leak`), so nothing reaches
Claude unjudged."""

TOOL_NAME = "leak_resistant_web_fetch"
"""The name of the tool a `FetchPage` is given to Claude as
(`StructuredTool.from_function`)."""

TOOL_DESCRIPTION = """\
Fetches the web page or document (HTML, PDF) at a URL and returns its text \
as Markdown. Give the full URL, with https://."""
"""The description of the tool a `FetchPage` is given to Claude as. The tool's
arguments are `FetchArgs`: LangChain cannot read them off a callable object's
signature."""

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

    bill: str
    """The bill the agent is estimating, its number and title: the judge is
    told it, so it knows whose estimate to look for."""

    blocked_domains: Sequence[str]
    """The sites that may not be fetched, as domains ('example.com') or
    domains with a path ('example.com/reports'). A URL with one anywhere in
    it is refused (see `block_url`)."""

    judge: BaseChatModel
    """The chat model that reads every page fetched and says whether it gives
    the answer away: the caller's, signed in as the caller chooses."""

    pages: list[Page] = field(default_factory=list[Page])
    """Every page asked for that a site answered with, or that was refused,
    in the order the answers came: the record of what the run read. Empty to
    begin with, and added to by each call."""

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
        if block_url(url, self.blocked_domains):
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
        if block_url(response.url, self.blocked_domains):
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
