from pydantic import BaseModel, ConfigDict

from agent.models.effect import Effect


class Effects(BaseModel):
    """The estimated effects of a bill's provisions on the budget.

    Each field's docstring is its description in the answer form Claude is
    given, so it is written for Claude.
    """

    model_config = ConfigDict(use_attribute_docstrings=True)

    effects: list[Effect]
    """One for each provision that changes a row of At a Glance. Empty when
    the bill would change neither spending nor revenues."""
