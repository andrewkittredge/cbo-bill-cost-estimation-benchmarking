from collections.abc import Sequence
from typing import Literal

from agent.models.line_item import LineItem

# The two figures a line item has for a year.
Figure = Literal["budget_authority", "amount"]


def year_totals(items: Sequence[LineItem], figure: Figure) -> dict[int, float]:
    """Add up one figure of several line items, year by year.

    Args:
        items: The line items.
        figure: Which of a year's figures to add up.

    Returns:
        The total by fiscal year, for every year any of the items has.
    """
    totals: dict[int, float] = {}
    for item in items:
        for year in item.years:
            value: float = getattr(year, figure)
            totals[year.fiscal_year] = totals.get(year.fiscal_year, 0.0) + value
    return totals
