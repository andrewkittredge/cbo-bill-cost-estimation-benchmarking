import requests
from markitdown import MarkItDown

CONVERTER = MarkItDown(enable_plugins=False)
"""Turns what the request brought (HTML or a PDF) into Markdown."""

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; research-fetch/1.0)"}
"""Sent with the request: some sites refuse the requests library's own
User-Agent."""

TIMEOUT = 30
"""How long the site has to answer, in seconds."""


def bill_text_of(bill_url: str) -> str:
    """The text of a bill.

    Args:
        bill_url: Where govinfo.gov publishes the bill's text.

    Returns:
        The whole text read from there, as Markdown: one request from this
        machine (govinfo.gov answers a script, which congress.gov does not).

    Raises:
        requests.RequestException: If the request fails, the site answers
            with an error, or it sends the request on to another page:
            that is how govinfo.gov answers for a text it does not publish,
            and the page it sends to does not answer with an error.
        MarkItDownException: If what came back could not be read as text.
    """
    response = requests.get(bill_url, headers=HEADERS, timeout=TIMEOUT, allow_redirects=False)
    response.raise_for_status()
    if response.is_redirect:
        elsewhere = response.headers["Location"]
        raise requests.HTTPError(f"{bill_url} is not published: the request was sent on to {elsewhere}.", response=response)
    converted = CONVERTER.convert_response(response)
    return converted.text_content
