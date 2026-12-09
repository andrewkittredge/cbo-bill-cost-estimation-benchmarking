from pydantic import BaseModel, ConfigDict

from agent.models.component import Component


class Outline(BaseModel):
    """The outline of a cost estimate: everything but the figures.

    Each field's docstring is its description in the answer form Claude is
    given, so it is written for Claude.
    """

    model_config = ConfigDict(use_attribute_docstrings=True)

    bill: str
    """The bill's number and title: 'H.R. 3168, National Earthquake Hazards
    Reduction Program Reauthorization Act of 2026'."""

    version: str
    """The version estimated, as a cost estimate heads it: 'As ordered
    reported by the House Committee on Science, Space, and Technology on
    July 21, 2026'."""

    summary: str
    """One or two plain paragraphs with no markup on what the bill would do,
    from its text."""

    first_year: int
    """The first fiscal year of the estimate: the first that starts after
    the bill is assumed to be enacted."""

    assumptions: str
    """Two to four plain sentences with no markup: when the bill is assumed
    to be enacted, whether the amounts it authorizes are assumed to be
    appropriated, and anything else every component's figures rest on."""

    components: list[Component]
    """One entry per effect on the budget that gets its own rows in the
    table. Empty if the bill would change neither spending nor revenues."""

    pay_as_you_go_applies: bool
    """Whether statutory pay-as-you-go procedures apply: true when the bill
    would change direct spending or revenues."""

    increases_long_term_direct_spending: bool
    """Whether the bill would increase net direct spending in any of the
    four consecutive 10-year periods that begin after the estimate's ten
    years."""

    increases_long_term_deficits: bool
    """Whether the bill would increase on-budget deficits in any of those
    four 10-year periods."""

    intergovernmental_mandate: bool
    """Whether the bill contains an intergovernmental mandate as the
    Unfunded Mandates Reform Act defines it: an enforceable duty on state,
    local or tribal governments."""

    private_sector_mandate: bool
    """Whether the bill contains a private-sector mandate as that act
    defines it."""
