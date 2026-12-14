from pydantic import BaseModel, ConfigDict


class GlanceRow(BaseModel):
    """One row of the At a Glance box of CBO's estimate, in millions of dollars.

    Each field's docstring is its description in the answer form Claude is
    given, so it is written for Claude.
    """

    model_config = ConfigDict(use_attribute_docstrings=True)

    first: float | None
    """The amount in the box's first column, in millions of dollars. 0 for
    an asterisk (under $500,000 either way). null where the box says 'not
    estimated'."""

    five: float | None
    """The amount in its second column, in the same way."""

    ten: float | None
    """The amount in its third column, in the same way."""
