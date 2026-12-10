from anthropic.types.beta import (
    BetaBase64PDFSource,
    BetaContentBlock,
    BetaDocumentBlock,
    BetaPlainTextSource,
    BetaTextBlock,
    BetaWebFetchBlock,
    BetaWebFetchToolResultBlock,
    BetaWebFetchToolResultErrorBlock,
)

from evals.cbo.dataset.read_cbo.page_text import page_text

URL = "https://www.cbo.gov/publication/1"


def fetched(source: BetaPlainTextSource | BetaBase64PDFSource) -> BetaContentBlock:
    """The block the API's web fetch answers with for a page it got."""
    document = BetaDocumentBlock(type="document", source=source, title="H.R. 1")
    page = BetaWebFetchBlock(type="web_fetch_result", url=URL, content=document)
    return BetaWebFetchToolResultBlock(type="web_fetch_tool_result", tool_use_id="t", content=page)


def test_the_page_is_the_first_one_fetched_as_text():
    """A PDF fetched before it is passed over, and so is Claude's own text."""
    pdf_source = BetaBase64PDFSource(type="base64", media_type="application/pdf", data="JVBERg==")
    text_source = BetaPlainTextSource(type="text", media_type="text/plain", data="# H.R. 1")
    said = BetaTextBlock(type="text", text="Fetching.")
    blocks = [said, fetched(pdf_source), fetched(text_source)]
    assert page_text(blocks) == "# H.R. 1"


def test_there_is_no_page_when_the_fetch_failed():
    """The API answers a refused fetch with an error block."""
    error = BetaWebFetchToolResultErrorBlock(type="web_fetch_tool_result_error", error_code="url_not_accessible")
    refused = BetaWebFetchToolResultBlock(type="web_fetch_tool_result", tool_use_id="t", content=error)
    assert page_text([refused]) is None
