from typing import Literal

from pydantic import BaseModel, ConfigDict

# How sure a researcher is of a value.
Confidence = Literal["high", "medium", "low"]


class Part(BaseModel):
    """One named figure a computed value is worked out from.

    Each field's docstring is its description in the answer form Claude is
    given, so it is written for Claude.
    """

    model_config = ConfigDict(use_attribute_docstrings=True)

    name: str
    """A new snake_case name."""

    description: str
    """One sentence precise enough to research again."""

    unit: str
    """The unit the value is in."""

    expression: str
    """Empty when the value is one figure read from a source. When it is
    computed from several figures, the arithmetic over part names that gives
    it."""

    value: float
    """The figure, in this part's unit. 0 if it has an expression."""

    source_url: str
    """URL of the page the value comes from. Empty if none."""

    source_title: str
    """The title of that page. Empty if none."""

    note: str
    """One or two sentences: what the number covers, how it was derived from
    the source, and its date."""

    confidence: Confidence
    """How sure you are of the value."""
