from pydantic.dataclasses import dataclass

from build_dataset.reference.reference import Reference


@dataclass
class Expected(Reference):
    """An example's reference outputs: CBO's estimate, and two columns read from its table.

    The columns repeat what the table (`cbo`) holds, for reading in
    LangSmith: nothing reads them back, and an example is read as a
    `Reference`.
    """

    CBO_total_cost: float
    """What CBO's table says the bill costs in all, in millions of dollars
    (`total_cost`: direct spending less revenues, plus spending subject to
    appropriation, all three over the longest period CBO estimates them
    all over): the figure the agent is scored on."""

    periods: list[str]
    """The headings of the three columns of CBO's At a Glance table."""
