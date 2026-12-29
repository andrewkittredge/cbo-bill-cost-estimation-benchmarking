from answer_form.answer_form import AnswerForm


class Windows(AnswerForm):
    """One row of At a Glance: an amount under each of the table's three columns.

    Each field's docstring is its description in the answer form Claude is
    given, so it is written for Claude.
    """

    first: float | None
    """The amount under the first column (the estimate's first fiscal year),
    in millions of dollars. Positive is an increase, negative a decrease.
    null where the amount is not estimated."""

    five: float | None
    """The amount under the second column (as a rule its first five fiscal
    years), in the same way."""

    ten: float | None
    """The amount under the third column (as a rule its first ten fiscal
    years), in the same way."""
