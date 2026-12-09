from agent.estimate.window_total import window_total
from agent.estimate.year_totals import year_totals
from agent.models.cost_estimate import CostEstimate
from evals.cbo.compare_models.line import Line


def line_total(line: Line, estimate: CostEstimate) -> float | None:
    """The agent's amount for one line of a comparison.

    Args:
        line: The line, which names one of the agent's components or none.
        estimate: The agent's estimate.

    Returns:
        The component's outlays (or revenues) over the line's period, in
        millions of dollars. None if the line names no component that has
        figures.
    """
    items = [item for item in estimate.line_items if item.name == line.component]
    if not items:
        return None
    by_year = year_totals(items, "amount")
    length = line.last_year - line.first_year + 1
    return window_total(by_year, line.first_year, length)
