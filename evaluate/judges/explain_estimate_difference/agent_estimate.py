from dataclasses import dataclass


@dataclass
class AgentEstimate:
    """The agent's figure for what CBO's headline figure is of."""

    # The label of the table's row the figure is in.
    row: str
    # The heading of the column of CBO's box the figure is under: '2027-2036'.
    period: str
    # The agent's amount in that row and column, in millions of dollars.
    millions: float
