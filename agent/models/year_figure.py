from pydantic import BaseModel, ConfigDict


class YearFigure(BaseModel):
    """A line item's figures for one fiscal year.

    Each field's docstring is its description in the answer form Claude is
    given, so it is written for Claude.
    """

    model_config = ConfigDict(use_attribute_docstrings=True)

    fiscal_year: int
    """The federal fiscal year (October through September), named by the
    calendar year it ends in."""

    budget_authority: float
    """For spending: the change in budget authority that year, in millions
    of nominal dollars (for spending subject to appropriation, the amount
    authorized or estimated to be needed). 0 for a revenue component."""

    amount: float
    """The change in outlays that year, or for a revenue component the
    change in revenues, in millions of nominal dollars. Positive for an
    increase, negative for a decrease."""
