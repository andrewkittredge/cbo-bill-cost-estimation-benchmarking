import requests
from langsmith.schemas import Example
from markitdown import MarkItDown

from evals.cbo.dataset.cases.case import Case

# Turns what the request brought (HTML or a PDF) into Markdown.
CONVERTER = MarkItDown(enable_plugins=False)

# Sent with the request: some sites refuse the requests library's own
# User-Agent.
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; research-fetch/1.0)"}

# How long the site has to answer, in seconds.
TIMEOUT = 30


def bill_text_of(case: Case, saved: Example | None) -> str:
    """The text of a case's bill.

    Args:
        case: The case.
        saved: The case's example in the LangSmith dataset, if it has one.

    Returns:
        The text the saved example holds, when it was read from the case's
        `bill_url`. Otherwise the whole text read from there now, as
        Markdown, so each bill is fetched once: one request from this
        machine (govinfo.gov answers a script, which congress.gov does not).

    Raises:
        requests.RequestException: If the text has to be read and the
            request fails or the site answers with an error.
        MarkItDownException: If what came back could not be read as text.
    """
    inputs = saved.inputs if saved and saved.inputs else {}
    match inputs:
        case {"bill_url": case.bill_url, "bill_text": str(text)}:
            return text
        case _:
            response = requests.get(case.bill_url, headers=HEADERS, timeout=TIMEOUT)
            response.raise_for_status()
            converted = CONVERTER.convert_response(response)
            return converted.text_content
