from pydantic import BaseModel, ConfigDict

from evals.cbo.judges.compare_models.glance_row import GlanceRow


class Comparison(BaseModel):
    """Claude's answer: the At a Glance box of CBO's estimate.

    Each field's docstring is its description in the answer form Claude is
    given, so it is written for Claude.
    """

    model_config = ConfigDict(use_attribute_docstrings=True)

    read_estimate: bool
    """Whether you fetched CBO's estimate and could read its figures."""

    comment: str
    """If you could not read the estimate, why not, in one or two plain
    sentences. Otherwise empty."""

    first_year: int
    """The first fiscal year of CBO's estimate: the first column of its At
    a Glance box. 0 if you could not read the estimate."""

    direct_spending: GlanceRow
    """The box's row 'Direct Spending (Outlays)'."""

    revenues: GlanceRow
    """Its row 'Revenues'."""

    deficit: GlanceRow
    """Its row 'Increase or Decrease (-) in the Deficit'."""

    spending_subject_to_appropriation: GlanceRow
    """Its row 'Spending Subject to Appropriation (Outlays)'."""
