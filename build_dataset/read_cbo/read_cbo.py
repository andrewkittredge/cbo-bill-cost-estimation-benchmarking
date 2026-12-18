from pathlib import Path

from anthropic.types.beta import (
    BetaContentBlock,
    BetaMessageParam,
    BetaWebFetchTool20250910Param,
)

from build_dataset.read_cbo.cbo_answer import CboAnswer
from build_dataset.read_cbo.estimate_section import estimate_section
from build_dataset.read_cbo.page_text import page_text
from build_dataset.reference.reference import Reference
from llm.credentials.client import client
from llm.llm_error import LLMError
from llm.model import BETAS, FALLBACKS, MODEL

INSTRUCTIONS_PATH = Path(__file__).with_name("instructions.md")
"""The file of the system prompt."""

INSTRUCTIONS = INSTRUCTIONS_PATH.read_text(encoding="utf-8")
"""The system prompt."""

PROMPT_PATH = Path(__file__).with_name("prompt.md")
"""The file of the message that names the bill and where CBO's estimate is."""

PROMPT_TEMPLATE = PROMPT_PATH.read_text(encoding="utf-8")
"""The message that names the bill and where CBO's estimate is."""

FETCH_TOOL: BetaWebFetchTool20250910Param = {
    "type": "web_fetch_20250910",
    "name": "web_fetch",
    "max_uses": 3,
    "allowed_domains": ["cbo.gov"],
}
"""Claude's one tool, which Anthropic's servers run (cbo.gov refuses a download
from a script here): it may fetch from CBO's site only, the estimate's page and
the PDF it links to, with one fetch to spare. This version of the tool puts
each page it fetched in the reply whole, which is where the estimate kept in
the dataset comes from (`page_text`, then `estimate_section`)."""

RESUMES = 3
"""How many times a reply the API paused while fetching is sent back."""


def read_cbo(bill: str, cbo_url: str) -> Reference:
    """Read CBO's cost estimate from its website: the page and its At a Glance box.

    One Claude call through the Anthropic client, with the API's web fetch
    as its only tool.

    Args:
        bill: The bill's number and title.
        cbo_url: The estimate's page on cbo.gov.

    Returns:
        The estimate's address, the estimate in the page the API's web fetch
        returned (Markdown: `estimate_section`) and the box Claude copied
        from the page.

    Raises:
        LLMError: If Claude declines, its answer is cut off, or it could
            not read the box, no page came back as text, or the page has no
            estimate where one is looked for.
        anthropic.APIError: If an API call fails.
    """
    prompt = PROMPT_TEMPLATE.format(bill=bill, cbo_url=cbo_url)
    messages: list[BetaMessageParam] = [{"role": "user", "content": prompt}]
    anthropic_client = client()
    blocks: list[BetaContentBlock] = []
    for _ in range(RESUMES + 1):
        response = anthropic_client.beta.messages.parse(
            model=MODEL,
            max_tokens=16000,
            system=INSTRUCTIONS,
            tools=[FETCH_TOOL],
            messages=messages,
            output_format=CboAnswer,
            betas=BETAS,
            fallbacks=FALLBACKS,
        )
        blocks.extend(response.content)
        match response.stop_reason:
            case "pause_turn":
                messages.append({"role": "assistant", "content": response.content})
            case "end_turn":
                answer = response.parsed_output
                if answer is None or answer.glance is None:
                    problem = answer.problem if answer else "no answer"
                    raise LLMError(f"CBO's estimate at {cbo_url} could not be read: {problem}")
                page = page_text(blocks)
                if page is None:
                    raise LLMError(f"No page came back from {cbo_url} as text.")
                estimate = estimate_section(page)
                if estimate is None:
                    raise LLMError(f"The page at {cbo_url} has no estimate where one is looked for.")
                return Reference(cbo_url=cbo_url, cbo=answer.glance, page=estimate)
            case reason:
                raise LLMError(f"Reading {cbo_url} stopped early: {reason}.")
    raise LLMError(f"Reading {cbo_url} was still paused after {RESUMES} resumes.")
