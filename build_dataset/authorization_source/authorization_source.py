from answer_form.answer_form import AnswerForm


class AuthorizationSource(AnswerForm):
    """Claude's answer: where the spending subject to appropriation of CBO's estimate comes from.

    Each field's docstring is its description in the answer form Claude is
    given, so it is written for Claude.
    """

    reason: str
    """One or two plain sentences: where the estimate says the figure comes
    from, with the amounts it names."""

    specified_authorization: bool
    """Whether the figure is a specified authorization: spending subject to
    appropriation of which more than half is the outlays from amounts the
    bill, or the law whose authorization it extends, names in dollars."""
