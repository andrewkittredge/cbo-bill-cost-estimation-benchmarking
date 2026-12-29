from agent.subagents.step_3_analyst.effect import Effect
from answer_form.answer_form import AnswerForm


class Effects(AnswerForm):
    """The estimated effects of a bill's provisions on the budget.

    Each field's docstring is its description in the answer form Claude is
    given, so it is written for Claude.
    """

    effects: list[Effect]
    """One for each provision that changes a row of At a Glance. Empty when
    the bill would change neither spending nor revenues."""
