from tabulate import tabulate

from agent.models.node import Node
from evals.cbo.compare_models.cell import cell
from evals.cbo.compare_models.comparison import Comparison

HEADERS = ["Quantity", "CBO's variable", "CBO's value", "Agent's variable", "Agent's value", "Note"]


def comparison_markdown(
    comparison: Comparison,
    formula: str,
    nodes: dict[str, Node],
    values: dict[str, float | None],
) -> str:
    """Write a comparison of CBO's model and the agent's as markdown.

    Args:
        comparison: CBO's model and its lines, each matched to one of the
            agent's variables or to none.
        formula: The agent's formulas, as text.
        nodes: The agent's variables, by name.
        values: The value of each of the agent's variables, None where it
            has none.

    Returns:
        Both models' formulas, then a table with one row per line: CBO's
        variable and value beside the agent's. The agent's value and unit
        are the model's own, not Claude's copy of them.
    """
    blank = Node()
    rows: list[list[str]] = []
    for line in comparison.lines:
        node = nodes.get(line.model_name, blank)
        value = values.get(line.model_name)
        row = [
            cell(line.quantity),
            cell(line.cbo_name),
            cell(line.cbo_value, line.cbo_unit),
            cell(line.model_name),
            cell(value, node.unit),
            cell(line.note),
        ]
        rows.append(row)
    table = tabulate(rows, HEADERS, tablefmt="pipe", disable_numparse=True)
    return f"""\
CBO's model:

```
{comparison.cbo_formula}
```

The agent's model:

```
{formula}
```

{table}"""
