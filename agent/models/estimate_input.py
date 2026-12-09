from pydantic import BaseModel, ConfigDict


class EstimateInput(BaseModel):
    """One figure a line item's amounts were worked out from.

    Each field's docstring is its description in the answer form Claude is
    given, so it is written for Claude.
    """

    model_config = ConfigDict(use_attribute_docstrings=True)

    name: str
    """What the figure is, in a few plain words: 'Permit applications
    pending'."""

    value: float
    """The figure, in its unit."""

    unit: str
    """The unit the value is in."""

    source_url: str
    """URL of the page the figure comes from: one you actually retrieved.
    Empty if it is your own assumption."""

    source_title: str
    """The title of that page. Empty if none."""

    note: str
    """One or two sentences: what the figure covers, its date, and how it
    was taken from the source or why it was assumed."""
