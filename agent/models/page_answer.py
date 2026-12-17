from pydantic import BaseModel, ConfigDict

from agent.models.passage import Passage


class PageAnswer(BaseModel):
    """What a web page has on a question: the page reader's answer.

    Each field's docstring is its description in the answer form Claude is
    given, so it is written for Claude.
    """

    model_config = ConfigDict(use_attribute_docstrings=True)

    covers: str
    """One sentence: what the page is and what it covers or, if it could not
    be read, why."""

    passages: list[Passage]
    """The passages that answer the question or come close, the best first, at
    most eight. Empty when the page has none."""

    links: list[str]
    """The full URLs of at most five links in the page that are likely to
    lead to what was asked for. Empty when there are none."""
