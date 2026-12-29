from dataclasses import dataclass


@dataclass
class Figure:
    """One of the two figures the agent is scored on: CBO's amount and the agent's."""

    row: str
    """The label of the table's row the figure is in."""

    period: str
    """The heading of the column of CBO's table the figure is under:
    '2027-2036'."""

    cbo_millions: float | None
    """CBO's amount in that row and column, in millions of dollars. None
    where CBO did not estimate it."""

    agent_millions: float | None
    """The agent's amount in the same row and column of its own table. None
    where the agent gave none."""
