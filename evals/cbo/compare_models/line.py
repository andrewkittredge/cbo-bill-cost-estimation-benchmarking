from pydantic import BaseModel, ConfigDict

from agent.models.budget_category import BudgetCategory


class Line(BaseModel):
    """One component of CBO's estimate or the analyst's: one line of the comparison.

    Each field's docstring is its description in the answer form Claude is
    given, so it is written for Claude.
    """

    model_config = ConfigDict(use_attribute_docstrings=True)

    cbo_title: str
    """What CBO's estimate calls the component: the label of its rows in the
    estimate's table, or, where the estimate has no table, a few plain words
    for the effect its text gives a figure for. Empty if CBO's estimate has
    no such component."""

    category: BudgetCategory
    """The part of the budget the component changes."""

    first_year: int
    """The first fiscal year of the period cbo_total covers. For a line with
    no CBO component, the first fiscal year of the analyst's estimate."""

    last_year: int
    """The last fiscal year of that period. For a line with no CBO
    component, the tenth fiscal year of the analyst's estimate."""

    cbo_total: float | None
    """CBO's figure for the component over that period, in millions of
    dollars: its estimated outlays, or its revenues for a revenue component.
    0 for an amount the estimate calls insignificant. null if the estimate
    states no figure for it, or has no such component."""

    component: str
    """The name of the analyst's component that stands for the same effect,
    exactly as the analyst's estimate gives it in backticks. Empty if the
    analyst has none."""

    note: str
    """One plain sentence with no markup: how the two differ (in what they
    count, the population, the timing or the source), or what the side that
    lacks the component does instead."""
