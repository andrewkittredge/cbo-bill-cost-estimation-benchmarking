from answer_form.answer_form import AnswerForm


class Explanation(AnswerForm):
    """Claude's answer: why each of the agent's two scored figures differs from CBO's.

    Each field's docstring is its description in the answer form Claude is
    given, so it is written for Claude.
    """

    direct_spending: str
    """Why the analyst's amount of direct spending differs from CBO's, as
    plain Markdown in under 300 words: the two figures and the main reason
    first, then each cause."""

    spending_subject_to_appropriation: str
    """Why the analyst's amount of spending subject to appropriation differs
    from CBO's, in the same way."""
