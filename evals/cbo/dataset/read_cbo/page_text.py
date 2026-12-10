from collections.abc import Iterable

from anthropic.types.beta import (
    BetaContentBlock,
    BetaDocumentBlock,
    BetaPlainTextSource,
    BetaWebFetchBlock,
    BetaWebFetchToolResultBlock,
)


def page_text(blocks: Iterable[BetaContentBlock]) -> str | None:
    """The text of the first web page among the blocks of Claude's replies.

    The API's web fetch answers with the page as Markdown, under a header of
    the page's metadata, and that text is in the reply as the API wrote it:
    Claude does not retype it.

    Args:
        blocks: The content blocks of the replies, in order.

    Returns:
        The page's text, or None if no page was fetched as text (a fetch
        that failed, or a PDF, is passed over).
    """
    for block in blocks:
        match block:
            case BetaWebFetchToolResultBlock(
                content=BetaWebFetchBlock(
                    content=BetaDocumentBlock(source=BetaPlainTextSource(data=text))
                )
            ):
                return text
            case _:
                pass
    return None
