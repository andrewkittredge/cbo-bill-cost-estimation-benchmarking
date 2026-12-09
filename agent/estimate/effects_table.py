from typing import get_args

from tabulate import tabulate

from agent.estimate.category_rows import category_rows
from agent.estimate.period_label import period_label
from agent.estimate.periods import FIVE_YEARS, TEN_YEARS
from agent.models.budget_category import BudgetCategory
from agent.models.cost_estimate import CostEstimate

# The parts of the budget, in the order a cost estimate's table gives them.
CATEGORIES: tuple[BudgetCategory, ...] = get_args(BudgetCategory)

# What stands in for the table when the estimate has no figures.
NO_EFFECTS = "No budgetary effects were estimated."


def effects_table(estimate: CostEstimate) -> str:
    """Write an estimate's table of budgetary effects (its Table 1) as markdown.

    Args:
        estimate: The estimate.

    Returns:
        One row of figures per fiscal year for each component, grouped by
        part of the budget, with the totals of the first five years and of
        all ten. A sentence in its place when no component has figures.
    """
    rows: list[list[str]] = []
    for category in CATEGORIES:
        rows += category_rows(estimate, category)
    if not rows:
        return NO_EFFECTS
    first_year = estimate.outline.first_year
    years = [str(year) for year in range(first_year, first_year + TEN_YEARS)]
    five = period_label(first_year, FIVE_YEARS)
    ten = period_label(first_year, TEN_YEARS)
    headers = ["By Fiscal Year, Millions of Dollars", *years, five, ten]
    return tabulate(rows, headers, tablefmt="pipe", disable_numparse=True)
