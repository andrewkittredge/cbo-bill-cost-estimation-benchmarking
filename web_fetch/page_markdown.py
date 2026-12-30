import tempfile
from pathlib import Path

from diskcache import Cache  # pyright: ignore[reportMissingTypeStubs]
from markitdown import MarkItDown
from requests_cache import NEVER_EXPIRE, CachedSession

from web_fetch.fetched_page import FetchedPage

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
is not kept. Delete the file, and the folder `MARKDOWN_PATH`, for fresh pages."""

SESSION = CachedSession(CACHE_PATH, expire_after=NEVER_EXPIRE)
"""Makes the requests, and answers one made before from the file
`CACHE_PATH`."""

MARKDOWN_PATH = CACHE_FOLDER / "web-fetch-markdown"
"""The folder that keeps every page's Markdown, so that none is converted
again: a long PDF takes minutes to convert. Delete it to convert the pages
again."""

MARKDOWN = Cache(MARKDOWN_PATH, eviction_policy="none")
"""Keeps what `page_markdown` answered for each URL in the folder
`MARKDOWN_PATH`, and never drops any of it."""


@MARKDOWN.memoize()  # pyright: ignore[reportUntypedFunctionDecorator, reportUnknownMemberType]
def page_markdown(url: str) -> tuple[str, FetchedPage]:
    """Fetch a page and turn it into Markdown, once: a URL asked for again is answered from `MARKDOWN`.

    The request is made from this machine. A fetch that fails raises, and is
    not kept: the URL is requested again the next time it is asked for.

    Args:
        url: The page's URL.

    Returns:
        All of the page's text as Markdown, and where the request ended with
        the page's title.

    Raises:
        requests.RequestException: If the request fails, or the site answers
            it with an error.
        markitdown.MarkItDownException: If what the site answered with cannot
            be turned into Markdown: a PDF over markitdown's limits, say.
    """
    response = SESSION.get(url, headers=HEADERS, timeout=TIMEOUT)
    response.raise_for_status()
    converted = CONVERTER.convert_response(response)
    # Plain strings, for the cache: an HTML page's title comes as a string of
    # BeautifulSoup's, which holds the whole parsed page and is kept with it.
    markdown = str(converted.text_content)
    found_title = converted.title or ""
    title = str(found_title)
    fetched = FetchedPage(response.url, title)
    return markdown, fetched
