from pydantic import BaseModel, ConfigDict

from agent.models.confidence import Confidence
from agent.models.estimate_input import EstimateInput
from agent.models.year_figure import YearFigure


class LineItem(BaseModel):
    """The figures for one component of a cost estimate, and what they rest on.

    Each field's docstring is its description in the answer form Claude is
    given, so it is written for Claude.
    """

    model_config = ConfigDict(use_attribute_docstrings=True)

    name: str
    """The name of the component estimated, exactly as it was given."""

    years: list[YearFigure]
    """One entry per fiscal year, for the ten years that start with the
    estimate's first year, in order. A year with no effect has zeros."""

    basis: str
    """The basis of the estimate, as one plain paragraph with no markup:
    how the amounts were worked out from the inputs, the assumptions about
    timing and behavior, and what makes them uncertain."""

    inputs: list[EstimateInput]
    """The figures the amounts were worked out from: the people or units
    affected, what each costs or pays, the rates applied."""

    confidence: Confidence
    """How sure you are of the amounts."""

    def total(self, first_year: int, last_year: int) -> float:
        """Add up the amounts of a period of fiscal years.

        Args:
            first_year: The period's first fiscal year.
            last_year: Its last.

        Returns:
            The outlays (or revenues) over the period, in millions of
            dollars. A year with no entry counts as zero.
        """
        amounts = [year.amount for year in self.years if first_year <= year.fiscal_year <= last_year]
        return sum(amounts)
