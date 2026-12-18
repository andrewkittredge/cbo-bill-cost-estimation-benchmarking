from pathlib import Path

from pydantic import BaseModel, ConfigDict, computed_field

from agent.models.markdown.template import template
from agent.models.windows import Windows

PATH = Path(__file__).with_name("at_a_glance_table.md.jinja")
"""The Jinja template, beside this file, of the table's layout as a page."""

TEMPLATE = template(PATH)
"""The layout of the table as a page."""


class AtAGlanceTable(BaseModel):
    """A prediction of the At a Glance table of CBO's cost estimate of a bill.

    Each field's docstring is its description in the answer form Claude is
    given, so it is written for Claude. Written out (`model_dump`), it has
    the deficit's row too, worked out from the others.
    """

    model_config = ConfigDict(use_attribute_docstrings=True)

    bill: str
    """The bill's number and title: 'H.R. 3168, National Earthquake Hazards
    Reduction Program Reauthorization Act of 2026'."""

    version: str
    """The version estimated, as a cost estimate heads it: 'As ordered
    reported by the House Committee on Science, Space, and Technology on
    July 21, 2026'."""

    first_year: int
    """The first fiscal year of the estimate: the first that starts after
    the bill is assumed to be enacted."""

    direct_spending: Windows
    """The table's row 'Direct Spending (Outlays)': the change in outlays
    that laws other than appropriation acts control."""

    revenues: Windows
    """Its row 'Revenues': the change in revenues."""

    spending_subject_to_appropriation: Windows
    """Its row 'Spending Subject to Appropriation (Outlays)': the outlays
    from appropriating what the bill authorizes or makes necessary."""

    basis: str
    """The basis of the figures, as one or two plain paragraphs with no
    markup: which provisions change the budget, the main figures each row
    rests on and where they came from, the assumptions about timing, and
    what makes the figures uncertain."""

    @computed_field
    @property
    def deficit(self) -> Windows:
        """The row 'Increase or Decrease (-) in the Deficit': direct spending less revenues."""
        spending = self.direct_spending
        revenues = self.revenues
        return Windows(
            first=spending.first - revenues.first,
            five=spending.five - revenues.five,
            ten=spending.ten - revenues.ten,
        )

    def markdown(self) -> str:
        """Write the table as markdown, as CBO lays the box out.

        Returns:
            The bill and its version, the table's four rows over its three
            periods, then the basis of the figures.
        """
        return TEMPLATE.render(glance=self)
