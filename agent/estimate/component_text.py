from tabulate import tabulate

from agent.estimate.cell import cell
from agent.models.component import Component
from agent.models.line_item import LineItem

HEADERS = ["Input", "Value", "Source", "Note"]

# What stands in for the basis of a component no analyst answered for.
NOT_ESTIMATED = "Not estimated."


def component_text(component: Component, item: LineItem | None) -> str:
    """Write the basis of the estimate for one component as markdown.

    Args:
        component: The component.
        item: Its line item. None: it was not estimated.

    Returns:
        The component's title and name, what it covers, then how its
        figures were worked out and a table of the inputs they rest on.
    """
    heading = f"### {component.title} (`{component.name}`)\n\n{component.description}"
    if item is None:
        return f"{heading}\n\n{NOT_ESTIMATED}"
    basis = f"{item.basis}\n\nConfidence: {item.confidence}."
    if not item.inputs:
        return f"{heading}\n\n{basis}"
    rows: list[list[str]] = []
    for entry in item.inputs:
        source = f"[{entry.source_title or entry.source_url}]({entry.source_url})"
        row = [
            cell(entry.name),
            cell(entry.value, entry.unit),
            cell(source if entry.source_url else ""),
            cell(entry.note),
        ]
        rows.append(row)
    table = tabulate(rows, HEADERS, tablefmt="pipe", disable_numparse=True)
    return f"{heading}\n\n{basis}\n\n{table}"
