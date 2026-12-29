from pathlib import Path
from typing import Any

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.runnables import Runnable
from langchain_core.runnables.config import ContextThreadPoolExecutor
from langchain_text_splitters import RecursiveCharacterTextSplitter

from leak_detection.leak import Leak

INSTRUCTIONS_PATH = Path(__file__).with_name("instructions.md")
"""The file of the system prompt."""

INSTRUCTIONS = INSTRUCTIONS_PATH.read_text(encoding="utf-8")
"""The system prompt."""

PROMPT_TEMPLATE = """\
The bill the analyst is estimating:
{bill}

The page, from {url}:
<page>
{text}
</page>"""


PART_CHARS = 150_000
"""A long page is judged in parts of this many characters. Claude Haiku's price
per token is five times higher for a prompt of more than 100,000 tokens. The
densest pages (tables of figures) have some 1.7 characters to a token, so a
part is at most some 88,000."""

OVERLAP_CHARS = 10_000
"""How much of the end of a part the next one repeats, in characters, so that a
sentence cut in two is whole in one of them."""

SPLITTER = RecursiveCharacterTextSplitter(chunk_size=PART_CHARS, chunk_overlap=OVERLAP_CHARS)
"""Cuts a long page into the parts it is judged in."""


def page_leak(model: BaseChatModel, bill: str, url: str, text: str) -> Leak:
    """Have Claude say whether a page reports CBO's estimate of a case's bill.

    All of the page is judged: a long one in parts, with a call for each, side
    by side.

    Args:
        model: The chat model that judges the page.
        bill: The case's bill, its number and title.
        url: Where the page came from.
        text: The page's text.

    Returns:
        The verdict, with its reason: of a page judged in parts, that of the
        first part that reports the estimate or, if none does, of the first.

    Raises:
        anthropic.APIError: If a Claude call fails.
        langchain_core.exceptions.OutputParserException: If Claude's answer
            is not a verdict.
    """
    judge: Runnable[Any, Any] = model.with_structured_output(Leak)  # pyright: ignore[reportUnknownMemberType, reportUnknownVariableType]
    system = SystemMessage(INSTRUCTIONS)
    # The splitter makes no part at all of a page with no text.
    parts = SPLITTER.split_text(text) or [text]
    requests: list[Any] = []
    for part in parts:
        prompt = PROMPT_TEMPLATE.format(bill=bill, url=url, text=part)
        asked = HumanMessage(prompt)
        requests.append([system, asked])
    # Not `judge.batch`: in a middleware's hook, which LangChain traces, it hands
    # each request two of LangSmith's tracers, and the second logs an error
    # ('No indexed run ID') when the request ends.
    with ContextThreadPoolExecutor() as executor:
        answers = executor.map(judge.invoke, requests)
        verdicts: list[Leak] = list(answers)
    leaks = [verdict for verdict in verdicts if verdict.reports_estimate]
    return leaks[0] if leaks else verdicts[0]
