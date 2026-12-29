from pydantic.dataclasses import dataclass

from build_dataset.reference.reference import Reference


@dataclass
class Expected(Reference):
    """An example's reference outputs: CBO's estimate, and three columns read from its table.

    The columns repeat what the table (`cbo`) holds, for reading in
    LangSmith: nothing reads them back, and an example is read as a
    `Reference`.
    """

    CBO_direct_spending: float | None
    """CBO's direct spending under the table's third column (ten years), in
    millions of dollars: one of the two figures the agent is scored on. None
    where CBO did not estimate it."""

    CBO_spending_subject_to_appropriation: float | None
    """CBO's spending subject to appropriation under the table's second
    column (five years), in millions of dollars: the other."""

    periods: list[str]
    """The headings of the three columns of CBO's At a Glance table."""
