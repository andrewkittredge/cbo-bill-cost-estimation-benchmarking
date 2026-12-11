from pydantic import BaseModel, ConfigDict

from agent.models.provision import Provision


class Legislation(BaseModel):
    """A bill as its text reads: its provisions, and which would change the budget.

    Each field's docstring is its description in the answer form Claude is
    given, so it is written for Claude.
    """

    model_config = ConfigDict(use_attribute_docstrings=True)

    bill: str
    """The bill's number and title: 'H.R. 3168, National Earthquake Hazards
    Reduction Program Reauthorization Act of 2026'."""

    version: str
    """The version read, as a cost estimate heads it: 'As ordered
    reported by the House Committee on Science, Space, and Technology on
    July 21, 2026'."""

    first_year: int
    """The first fiscal year of the estimate: the first that starts after
    the bill is assumed to be enacted."""

    provisions: list[Provision]
    """Every provision that might change spending or revenues from current
    law, and each one that looks as if it would but would not."""

    notes: str
    """What could not be read or is ambiguous in the text, in plain
    sentences with no markup. Empty when there is nothing to say."""
