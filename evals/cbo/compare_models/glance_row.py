from pydantic import BaseModel, ConfigDict


class GlanceRow(BaseModel):
    """One row of the At a Glance box of CBO's estimate.

    Each field's docstring is its description in the answer form Claude is
    given, so it is written for Claude.
    """

    model_config = ConfigDict(use_attribute_docstrings=True)

    first: float | None
    """The amount in the box's first column, the estimate's first fiscal
    year, in millions of dollars. 0 for an asterisk (between zero and
    $500,000). null where the box says 'not estimated' or you could not
    read it."""

    five: float | None
    """The amount in its second column, the first five fiscal years, in the
    same way."""

    ten: float | None
    """The amount in its third column, the first ten fiscal years, in the
    same way."""
