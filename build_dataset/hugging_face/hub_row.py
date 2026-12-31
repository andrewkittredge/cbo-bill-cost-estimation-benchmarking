from pydantic import TypeAdapter
from pydantic.dataclasses import dataclass

from common.at_a_glance.at_a_glance_table import AtAGlanceTable


@dataclass
class HubRow:
    """A row of the dataset on the Hugging Face Hub: one case. Its inputs
    and CBO's estimate are columns of their own; the At a Glance box is one
    column, nested as in the LangSmith example.

    Each field is a column, in this order, and is described in the dataset's
    card (README.md, beside this file).
    """

    id: str
    """A short name for the case."""

    cbo_estimate_published: str
    """The day CBO published its estimate."""

    bill: str
    """The bill's number and title."""

    bill_version: str
    """The version of the bill CBO scored, as CBO describes it."""

    bill_url: str
    """Where the bill's text is published on govinfo.gov."""

    bill_text: str
    """The text at `bill_url`, as Markdown."""

    cbo_estimate_url: str
    """The page of CBO's estimate."""

    cbo_at_a_glance: AtAGlanceTable
    """The At a Glance table of CBO's estimate, as the LangSmith example has
    it: `periods`, the headings of its three columns as printed, and three
    of its rows (`direct_spending`, `revenues`,
    `spending_subject_to_appropriation`), each with `first`, `five` and
    `ten`."""

    cbo_estimate_text: str
    """CBO's estimate as its page gives it (the box and the text), as Markdown."""


HUB_ROWS_ADAPTER = TypeAdapter(list[HubRow])
"""Writes the rows as the dicts the Hub dataset is made from."""
