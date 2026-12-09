from agent.models.budget_category import BudgetCategory
from agent.models.cost_estimate import CostEstimate
from agent.models.line_item import LineItem


def category_items(estimate: CostEstimate, category: BudgetCategory) -> list[LineItem]:
    """The line items of an estimate that change one part of the budget.

    Args:
        estimate: The estimate.
        category: The part of the budget.

    Returns:
        The line items of the components in that category, in the order of
        the components. A component with no line item is left out.
    """
    by_name = {item.name: item for item in estimate.line_items}
    items: list[LineItem] = []
    for component in estimate.outline.components:
        if component.category == category and component.name in by_name:
            items.append(by_name[component.name])
    return items
