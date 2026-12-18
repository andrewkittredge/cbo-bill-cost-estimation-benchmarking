from pathlib import Path

from build_dataset.find_cases.estimate import Estimate
from build_dataset.find_cases.parse_feed import parse_feed
from build_dataset.read_cbo.page_text import page_text
from build_dataset.read_cbo.read_cbo import FETCH_TOOL
from llm.credentials.client import client
from llm.llm_error import LLMError

FEED_URL = "https://www.cbo.gov/rss/119congress-cost-estimates.xml"
"""CBO's list of every cost estimate of the 119th Congress, as XML."""

FEED_MODEL = "claude-haiku-5-5"
"""The model that asks for CBO's list. It does nothing with it (the list is
read from the fetch's result, not from Claude's reply), so the cheapest one:
the list is about 200,000 tokens of input."""

PROMPT_PATH = Path(__file__).with_name("feed_prompt.md")
"""The file of the message that asks for CBO's list."""

PROMPT_TEMPLATE = PROMPT_PATH.read_text(encoding="utf-8")
"""The message that asks for CBO's list."""


def read_feed() -> list[Estimate]:
    """Read CBO's list of the 119th Congress's cost estimates from its website.

    One Claude call through the Anthropic client, with the API's web fetch
    as its only tool (cbo.gov refuses a download from a script here).

    Returns:
        The estimates, newest first.

    Raises:
        LLMError: If the list did not come back as text.
        anthropic.APIError: If the API call fails.
        xml.etree.ElementTree.ParseError: If what came back is not XML.
    """
    prompt = PROMPT_TEMPLATE.format(feed_url=FEED_URL)
    response = client().beta.messages.create(
        model=FEED_MODEL,
        max_tokens=200,
        tools=[FETCH_TOOL],
        messages=[{"role": "user", "content": prompt}],
    )
    xml = page_text(response.content)
    if xml is None:
        raise LLMError(f"No list came back from {FEED_URL} as text.")
    return parse_feed(xml)
