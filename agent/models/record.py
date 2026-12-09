from pydantic import BaseModel, ConfigDict

from agent.models.part import Confidence, Part


class Record(BaseModel):
    """The researched value for the variable: the form of a research answer.

    Each field's docstring is its description in the answer form Claude is
    given, so it is written for Claude.
    """

    model_config = ConfigDict(use_attribute_docstrings=True)

    found: bool
    """false if no defensible value could be found"""

    value: float
    """The single best value, in the requested unit: what the expression
    comes to, if there is one. 0 if not found."""

    unit: str
    """The unit the value is in: the variable's own."""

    expression: str
    """Empty when the value is one figure read from a source. When it is
    computed from several figures, the arithmetic over part names that gives
    it."""

    parts: list[Part]
    """One entry per new name used in the expression or in another part's
    expression. Empty if the expression is empty."""

    source_url: str
    """URL of the page the value comes from. Empty if none."""

    source_title: str
    """The title of that page. Empty if none."""

    note: str
    """One or two sentences: what the number covers, how it was derived from
    the source, and its date."""

    confidence: Confidence
    """How sure you are of the value."""
