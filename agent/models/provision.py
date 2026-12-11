from pydantic import BaseModel, ConfigDict

from agent.models.row import Row


class Provision(BaseModel):
    """A provision of a bill, and whether it would change the budget.

    Each field's docstring is its description in the answer form Claude is
    given, so it is written for Claude.
    """

    model_config = ConfigDict(use_attribute_docstrings=True)

    section: str
    """Where it is in the bill, with a few words naming it: 'Section 3(a),
    grants to states for seismic retrofits'."""

    change: str
    """What it changes from current law, as written, and how the agency
    would carry it out: who is affected, the amounts, rates, dates and
    formulas the text names, and the law it amends."""

    row: Row | None
    """The row of At a Glance it would change, or null when it would change
    neither spending nor revenues. A provision that changes two rows is two
    provisions."""

    reason: str
    """Why it falls in that row, or why it has no effect on the budget: it
    writes existing practice into law, say."""
