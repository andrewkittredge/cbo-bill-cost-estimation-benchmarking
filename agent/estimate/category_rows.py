from agent.estimate.category_items import category_items
from agent.estimate.figure_row import figure_row
from agent.estimate.periods import TEN_YEARS
from agent.estimate.year_totals import year_totals
from agent.models.budget_category import BudgetCategory
from agent.models.cost_estimate import CostEstimate
from agent.models.line_item import LineItem

# The heading of each part of the budget's rows, as a cost estimate words it.
HEADINGS: dict[BudgetCategory, str] = {
    "direct_spending": "Increases or Decreases (-) in Direct Spending",
    "revenues": "Increases or Decreases (-) in Revenues",
    "spending_subject_to_appropriation": "Increases in Spending Subject to Appropriation",
}

# The label of the row of budget authority, where the part has one.
AUTHORITY_LABELS: dict[BudgetCategory, str] = {
    "direct_spending": "Estimated Budget Authority",
    "spending_subject_to_appropriation": "Estimated Authorization",
}

# The label of the row of amounts.
AMOUNT_LABELS: dict[BudgetCategory, str] = {
    "direct_spending": "Estimated Outlays",
    "revenues": "Estimated Revenues",
    "spending_subject_to_appropriation": "Estimated Outlays",
}

TOTAL = "Total Changes"

# How many columns follow a row's label: the ten years and the two totals.
COLUMNS = TEN_YEARS + 2


def label_row(label: str) -> list[str]:
    """A row that holds only a label: a heading within the table."""
    blanks = [""] * COLUMNS
    return [f"**{label}**", *blanks]


def block_rows(
    label: str, items: list[LineItem], category: BudgetCategory, first_year: int
) -> list[list[str]]:
    """The rows of one component, or of a part's total: its label, then its figures."""
    rows = [label_row(label)]
    if category in AUTHORITY_LABELS:
        authority = year_totals(items, "budget_authority")
        rows.append(figure_row(AUTHORITY_LABELS[category], authority, first_year))
    amounts = year_totals(items, "amount")
    rows.append(figure_row(AMOUNT_LABELS[category], amounts, first_year))
    return rows


def category_rows(estimate: CostEstimate, category: BudgetCategory) -> list[list[str]]:
    """The rows of the table of budgetary effects for one part of the budget.

    Args:
        estimate: The estimate.
        category: The part of the budget.

    Returns:
        The part's heading, each of its components' rows (budget authority,
        where the part has it, then outlays or revenues), then the total of
        the components when there are several. None when the estimate has
        no line item in that part.
    """
    items = category_items(estimate, category)
    if not items:
        return []
    first_year = estimate.outline.first_year
    titles = {component.name: component.title for component in estimate.outline.components}
    rows = [label_row(HEADINGS[category])]
    for item in items:
        rows += block_rows(titles[item.name], [item], category, first_year)
    if len(items) > 1:
        rows += block_rows(TOTAL, items, category, first_year)
    return rows
