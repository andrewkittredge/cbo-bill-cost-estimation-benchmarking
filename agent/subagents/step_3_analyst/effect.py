from agent.subagents.step_1_reader.row import Row
from agent.subagents.step_4_writer.windows import Windows
from answer_form.answer_form import AnswerForm


class Effect(AnswerForm):
    """The estimated effect of one provision of a bill on one row of At a Glance.

    Each field's docstring is its description in the answer form Claude is
    given, so it is written for Claude.
    """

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
