from common.answer_form import AnswerForm
from common.at_a_glance.at_a_glance_table import AtAGlanceTable


class CboAnswer(AnswerForm):
    """Claude's answer: the At a Glance box of an estimate, or why it could not be read.

    Each field's docstring is its description in the answer form Claude is
    given, so it is written for Claude.
    """

    glance: AtAGlanceTable | None
    """The box, copied from the estimate. null if you could not read it."""

    problem: str
    """If you could not read the box, why not, in one or two plain
    sentences. Otherwise empty."""
