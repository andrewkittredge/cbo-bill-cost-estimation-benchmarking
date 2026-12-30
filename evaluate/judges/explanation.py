from answer_form.answer_form import AnswerForm


class Explanation(AnswerForm):
    """Claude's answer: why the agent's total cost of the bill differs from CBO's.

    The field's docstring is its description in the answer form Claude is
    given, so it is written for Claude.
    """

    explanation: str
    """Why the analyst's total cost differs from CBO's, as plain Markdown in
    under 300 words: the two totals and the main reason first, then each
    cause."""
