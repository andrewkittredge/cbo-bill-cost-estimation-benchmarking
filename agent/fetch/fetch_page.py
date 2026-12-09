import logging
from collections.abc import Sequence
from dataclasses import dataclass

import requests
from markitdown import MarkItDown, MarkItDownException

from agent.fetch.may_fetch import may_fetch
from agent.fetch.page import Page
from agent.fetch.page_leak import page_leak

log = logging.getLogger(__name__)

# Turns what a request brought (HTML, a PDF, a spreadsheet) into Markdown.
CONVERTER = MarkItDown(enable_plugins=False)

# Sent with every request: some sites refuse the requests library's own
# User-Agent.
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; research-fetch/1.0)"}

# How long a site has to answer, in seconds.
TIMEOUT = 30

# How much of a page Claude gets, in characters (some 50,000 tokens). The
# judge reads the same text, so nothing reaches Claude unjudged.
MAX_CHARS = 200_000

BLOCKED_TEXT = "This page is blocked. Use other sources."

WITHHELD_TEXT = """\
This page is withheld: it reports the Congressional Budget Office's estimate \
of the bill. Estimate the figure from other sources."""


@dataclass
class FetchPage:
    """Fetches a web page for a subagent, unless it gives the answer away.

    The fetch the CBO eval has the subagents use in place of the API's
    web_fetch: the request is made from this machine, so what
    Claude reads can be checked first. A page of a blocked site is not
    requested, and a page that Claude Haiku finds to report CBO's estimate of
    the bill (see `page_leak`) is withheld.
    """

    # The question the agent is answering, which names the bill.
    question: str
    # The sites that may not be fetched (see `may_fetch`).
    blocked_domains: Sequence[str]

    def __call__(self, url: str) -> tuple[str, Page | None]:
        """Fetch a page and return its text, or say why it can't be read.

        Args:
            url: The page's URL.

        Returns:
            What Claude is told, and the page for the run's record. For a
            page Claude may read, its text as Markdown and the page, of
            kind 'fetched'. For one it may not, that it is blocked or
            withheld and the page, of kind 'blocked' or 'withheld', so the
            run's pages list it. For a fetch that failed, why, and None.
        """
        if not may_fetch(url, self.blocked_domains):
            log.info("fetch blocked: %s", url)
            blocked = Page(url, "", "blocked")
            return BLOCKED_TEXT, blocked
        try:
            response = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
            response.raise_for_status()
        except requests.RequestException as error:
            log.info("fetch failed: %s: %s", url, error)
            return f"The fetch failed: {error}", None
        if not may_fetch(response.url, self.blocked_domains):
            log.info("fetch blocked: %s, which led to %s", url, response.url)
            blocked = Page(url, "", "blocked")
            return BLOCKED_TEXT, blocked
        try:
            converted = CONVERTER.convert_response(response)
        except MarkItDownException as error:
            log.info("fetch failed: %s: %s", url, error)
            return f"The page could not be read: {error}", None
        text = converted.text_content[:MAX_CHARS]
        title = converted.title or ""
        leak = page_leak(self.question, url, text)
        if leak.reports_estimate:
            log.info("fetch withheld: %s: %s", url, leak.reason)
            withheld = Page(url, title, "withheld")
            return WITHHELD_TEXT, withheld
        page = Page(url, title, "fetched")
        return text, page
