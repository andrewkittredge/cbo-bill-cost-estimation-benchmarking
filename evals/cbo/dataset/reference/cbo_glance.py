from pydantic import BaseModel, ConfigDict

from evals.cbo.dataset.reference.glance_row import GlanceRow


class CboGlance(BaseModel):
    """The At a Glance box of CBO's cost estimate of a bill, read from its page on cbo.gov.

    Each field's docstring is its description in the answer form Claude is
    given, so it is written for Claude.
    """

    model_config = ConfigDict(use_attribute_docstrings=True)

    periods: list[str]
    """The headings of the box's three columns, exactly as printed:
    '2027', '2027-2031', '2027-2036'."""

    direct_spending: GlanceRow
    """The row 'Direct Spending (Outlays)'."""

    revenues: GlanceRow
    """The row 'Revenues'."""

    deficit: GlanceRow
    """The row 'Increase or Decrease (-) in the Deficit'."""

    spending_subject_to_appropriation: GlanceRow
    """The row 'Spending Subject to Appropriation (Outlays)'."""
