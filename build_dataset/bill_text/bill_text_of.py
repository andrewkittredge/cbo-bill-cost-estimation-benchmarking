import requests
from markitdown import MarkItDown

# Turns what the request brought (HTML or a PDF) into Markdown.
CONVERTER = MarkItDown(enable_plugins=False)

# Sent with the request: some sites refuse the requests library's own
# User-Agent.
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; research-fetch/1.0)"}

# How long the site has to answer, in seconds.
TIMEOUT = 30


def bill_text_of(bill_url: str) -> str:
    """The text of a bill.

    Args:
        bill_url: Where govinfo.gov publishes the bill's text.

    Returns:
        The whole text read from there, as Markdown: one request from this
        machine (govinfo.gov answers a script, which congress.gov does not).

    Raises:
        requests.RequestException: If the request fails or the site answers
            with an error.
        MarkItDownException: If what came back could not be read as text.
    """
    response = requests.get(bill_url, headers=HEADERS, timeout=TIMEOUT)
    response.raise_for_status()
    converted = CONVERTER.convert_response(response)
    return converted.text_content
