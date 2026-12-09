from pydantic import BaseModel, ConfigDict


class Line(BaseModel):
    """One quantity of CBO's model or the analyst's: one line of the comparison.

    Each field's docstring is its description in the answer form Claude is
    given, so it is written for Claude.
    """

    model_config = ConfigDict(use_attribute_docstrings=True)

    quantity: str
    """What the quantity is, in a few plain words: 'Veterans newly eligible'."""

    cbo_name: str
    """The snake_case name the quantity has in cbo_formula. Empty if CBO's
    estimate has no such quantity."""

    cbo_value: float | None
    """CBO's figure for it, in cbo_unit. null if the estimate uses the
    quantity without stating a figure, or has no such quantity."""

    cbo_unit: str
    """The unit of cbo_value. Empty if there is none."""

    model_name: str
    """The name of the analyst's variable that stands for the same quantity,
    exactly as the model lists it. Empty if the model has none."""

    note: str
    """One plain sentence with no markup: how the two differ (in definition,
    population, period or source), or what the side that lacks the quantity
    does instead."""
