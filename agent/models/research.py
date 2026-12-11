from pydantic import BaseModel, ConfigDict

from agent.models.finding import Finding


class Research(BaseModel):
    """What research found on the effects of a bill's provisions on the budget.

    Each field's docstring is its description in the answer form Claude is
    given, so it is written for Claude.
    """

    model_config = ConfigDict(use_attribute_docstrings=True)

    findings: list[Finding]
    """The figures and facts found, each with the provision it bears on and
    the page it was read on."""

    missing: str
    """What was looked for and not found, in plain sentences with no
    markup, so that whoever works the figures out knows what to assume.
    Empty when nothing is missing."""
