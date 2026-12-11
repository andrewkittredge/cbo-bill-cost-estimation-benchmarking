from pydantic import BaseModel, ConfigDict

from agent.models.row import Row
from agent.models.windows import Windows


class Effect(BaseModel):
    """The estimated effect of one provision of a bill on one row of At a Glance.

    Each field's docstring is its description in the answer form Claude is
    given, so it is written for Claude.
    """

    model_config = ConfigDict(use_attribute_docstrings=True)

    section: str
    """The provision, by its section as the legislation's answer gives it."""

    row: Row
    """The row of At a Glance the amounts belong to."""

    amounts: Windows
    """The change from current law over the estimate's first fiscal year,
    its first five and its first ten."""

    method: str
    """How the amounts were worked out, in plain sentences with no markup:
    the timing assumed, what drives the amount each year, the figures used
    and where they came from, how those affected are expected to respond,
    and what makes the amounts uncertain."""
