from pathlib import Path
from typing import Any

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.runnables import Runnable

from build_dataset.authorization_source.authorization_source import AuthorizationSource

INSTRUCTIONS_PATH = Path(__file__).with_name("instructions.md")
"""The file of the system prompt."""

INSTRUCTIONS = INSTRUCTIONS_PATH.read_text(encoding="utf-8")
"""The system prompt."""

PROMPT_PATH = Path(__file__).with_name("prompt.md")
"""The file of the message that holds the bill, the figure and CBO's estimate."""

PROMPT_TEMPLATE = PROMPT_PATH.read_text(encoding="utf-8")
"""The message that holds the bill, the figure and CBO's estimate."""


def authorization_source_of(
    model: BaseChatModel,
    bill: str,
    millions: float,
    period: str,
    page: str,
) -> AuthorizationSource:
    """Have Claude say whether an estimate's spending subject to appropriation is a specified authorization.

    One Claude call, which fetches nothing: Claude is sent CBO's estimate
    as the case keeps it, and goes by what it says of where the figure
    comes from. The bill's text is not sent.

    Args:
        model: The chat model that reads the estimate.
        bill: The bill's number and title.
        millions: The estimate's spending subject to appropriation under
            the second column of its At a Glance table (five years), in
            millions of dollars.
        period: That column's heading, as '2027-2031'.
        page: CBO's estimate in its page (a `Reference`'s `page`).

    Returns:
        Whether the figure is the spending of amounts the law names in
        dollars, not one CBO worked out, with the reason.

    Raises:
        anthropic.APIError: If the Claude call fails.
        langchain_core.exceptions.OutputParserException: If Claude's answer
            is not an `AuthorizationSource`.
    """
    # The API's structured output: a model that thinks cannot be made to
    # answer with a tool call, which is LangChain's default.
    reader: Runnable[Any, Any] = model.with_structured_output(AuthorizationSource, method="json_schema")  # pyright: ignore[reportUnknownMemberType, reportUnknownVariableType]
    prompt = PROMPT_TEMPLATE.format(bill=bill, millions=millions, period=period, page=page)
    system = SystemMessage(INSTRUCTIONS)
    asked = HumanMessage(prompt)
    source: AuthorizationSource = reader.invoke([system, asked])
    return source
