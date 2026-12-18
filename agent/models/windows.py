from answer_form.answer_form import AnswerForm


class Windows(AnswerForm):
    """One row of At a Glance: an amount over each of the estimate's three periods.

    Each field's docstring is its description in the answer form Claude is
    given, so it is written for Claude.
    """

    first: float
    """The amount in the estimate's first fiscal year, in millions of
    dollars. Positive is an increase, negative a decrease. An amount under
    half a million dollars is still written as its estimate (0.2, not 0)."""

    five: float
    """The amount over its first five fiscal years, in the same way."""

    ten: float
    """The amount over its first ten fiscal years, in the same way."""
