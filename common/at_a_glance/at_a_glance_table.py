from common.answer_form import AnswerForm
from common.at_a_glance.windows import Windows


class AtAGlanceTable(AnswerForm):
    """The At a Glance table of a cost estimate of a bill: CBO's, or a prediction of it.

    Each field's docstring is its description in the answer form Claude is
    given, so it is written for Claude, whether it copies CBO's table or
    writes its own. The table's row 'Increase or Decrease (-) in the
    Deficit' is not kept.
    """

    periods: list[str]
    """The headings of the table's three columns: the estimate's first
    fiscal year, then the two longer periods that start with it, as '2027',
    '2027-2031', '2027-2036'."""

    direct_spending: Windows
    """The row 'Direct Spending (Outlays)': the change in outlays that laws
    other than appropriation acts control."""

    revenues: Windows
    """The row 'Revenues': the change in revenues."""

    spending_subject_to_appropriation: Windows
    """The row 'Spending Subject to Appropriation (Outlays)': the outlays
    from appropriating what the bill authorizes or makes necessary."""
