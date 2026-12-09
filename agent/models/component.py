from pydantic import BaseModel, ConfigDict

from agent.models.budget_category import BudgetCategory


class Component(BaseModel):
    """One budgetary effect of a bill: one block of rows in the estimate's table.

    Each field's docstring is its description in the answer form Claude is
    given, so it is written for Claude.
    """

    model_config = ConfigDict(use_attribute_docstrings=True)

    name: str
    """A snake_case name, unlike any other component's."""

    title: str
    """The label of its rows in the table, in a few words: the agency, the
    program or the provision ('Geological Survey', 'Survivor Benefits')."""

    category: BudgetCategory
    """The part of the budget it changes."""

    description: str
    """Two to four sentences precise enough for another analyst to estimate
    it without reading the rest: the sections of the bill behind it, what
    they change from current law, who or what is affected, and what is to be
    counted."""
