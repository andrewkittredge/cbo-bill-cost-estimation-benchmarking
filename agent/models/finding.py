from pydantic import BaseModel, ConfigDict


class Finding(BaseModel):
    """One thing research found that bears on a provision's effect on the budget.

    Each field's docstring is its description in the answer form Claude is
    given, so it is written for Claude.
    """

    model_config = ConfigDict(use_attribute_docstrings=True)

    section: str
    """The provision it bears on, by its section as the legislation's
    answer gives it."""

    finding: str
    """The figure, with its unit and the year or period it is for, or the
    fact: 'The program's appropriation for fiscal year 2026 was $175
    million', 'About 60 percent of those eligible enrolled in the first
    three years of a similar program'."""

    source: str
    """The URL of the page it was read on."""
