from pydantic import TypeAdapter
from pydantic.dataclasses import dataclass

from build_dataset.reference.glance_row import GlanceRow


@dataclass
class HubRow:
    """A row of the dataset on the Hugging Face Hub: one case, flat.

    Each field is a column, in this order, and is described in the dataset's
    card (README.md, beside this file).
    """

    id: str
    """A short name for the case."""

    published: str
    """The day CBO published its estimate."""

    bill: str
    """The bill's number and title."""

    version: str
    """The version of the bill CBO scored, as CBO describes it."""

    bill_url: str
    """Where the bill's text is published on govinfo.gov."""

    bill_text: str
    """The text at `bill_url`, as Markdown."""

    cbo_url: str
    """The page of CBO's estimate."""

    periods: list[str]
    """The headings of the three columns of the At a Glance box, as printed."""

    direct_spending: GlanceRow
    """The box's row 'Direct Spending (Outlays)'."""

    revenues: GlanceRow
    """Its row 'Revenues'."""

    deficit: GlanceRow
    """Its row 'Increase or Decrease (-) in the Deficit'."""

    spending_subject_to_appropriation: GlanceRow
    """Its row 'Spending Subject to Appropriation (Outlays)'."""

    cbo_page: str
    """CBO's estimate as its page gives it (the box and the text), as Markdown."""


HUB_ROWS_ADAPTER = TypeAdapter(list[HubRow])
"""Writes the rows as the dicts the Hub dataset is made from."""
