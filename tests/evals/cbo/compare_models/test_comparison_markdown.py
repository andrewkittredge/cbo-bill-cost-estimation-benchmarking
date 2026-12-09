import re

from agent.models.node import Node
from evals.cbo.compare_models.comparison import Comparison
from evals.cbo.compare_models.comparison_markdown import comparison_markdown
from evals.cbo.compare_models.line import Line

# The text before the table, and the table's rows with each run of spaces as one.
FORMULAS = """CBO's model:

```
cost = veterans * payment
```

The agent's model:

```
total = retirees * benefit
```

| Quantity """
HEADER = "| Quantity | CBO's variable | CBO's value | Agent's variable | Agent's value | Note |"
ROWS = [
    "| Veterans | veterans | 54,000 people | retirees | 50,000 people | CBO counts more. |",
    "| Payment | payment | | | | Not in the model. |",
    r"| Fees | | | fees | | CBO has none \| yet. |",
]


def test_writes_both_formulas_and_a_row_per_line():
    """Each line is a row: CBO's side from Claude, the agent's value and unit from the model."""
    veterans = Line(
        quantity="Veterans",
        cbo_name="veterans",
        cbo_value=54000,
        cbo_unit="people",
        model_name="retirees",
        note="CBO counts more.",
    )
    payment = Line(
        quantity="Payment",
        cbo_name="payment",
        cbo_value=None,
        cbo_unit="",
        model_name="",
        note="Not in the model.",
    )
    fees = Line(
        quantity="Fees",
        cbo_name="",
        cbo_value=None,
        cbo_unit="",
        model_name="fees",
        note="CBO has none\n| yet.",
    )
    comparison = Comparison(
        read_estimate=True,
        comment="",
        cbo_formula="cost = veterans * payment",
        lines=[veterans, payment, fees],
    )
    nodes = {"retirees": Node(unit="people", value=50000), "fees": Node(unit="USD")}
    values = {"retirees": 50000.0, "fees": None}
    markdown = comparison_markdown(comparison, "total = retirees * benefit", nodes, values)
    assert markdown.startswith(FORMULAS)
    table = markdown.splitlines()[12:]
    squeezed = [re.sub(" +", " ", row) for row in table]
    assert squeezed[0] == HEADER
    assert squeezed[2:] == ROWS
