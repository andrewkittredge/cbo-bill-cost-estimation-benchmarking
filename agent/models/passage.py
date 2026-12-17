from pydantic import BaseModel, ConfigDict


class Passage(BaseModel):
    """A passage of a web page that bears on the question asked of it.

    Each field's docstring is its description in the answer form Claude is
    given, so it is written for Claude.
    """

    model_config = ConfigDict(use_attribute_docstrings=True)

    text: str
    """The passage, copied word for word from the page: the sentences, or the
    rows of the table, that bear on the question."""

    context: str
    """What someone who cannot see the page needs to read the passage
    rightly: the heading or table it is under, its column headings, the unit
    (thousands or millions of dollars, people), the year or period, and
    whether a figure is an actual, an enacted amount, a request or a
    projection. Where it is not quite what was asked for (another year, a
    wider program), say how it differs."""

    values: list[str]
    """What the passage says on the question, one entry for each figure or
    fact that bears on it, each complete on its own: the figure as printed
    with its unit, what it is of, the year or period, and whether it is an
    actual, an enacted amount, a request or a projection. From a table in
    thousands of dollars: "$90,000 thousand, appropriation for the Office of
    Samples, fiscal year 2026, enacted"."""
