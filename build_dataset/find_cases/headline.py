from dataclasses import dataclass


@dataclass
class Headline:
    """The headline figure of a cost estimate."""

    millions: float
    """The figure in millions of dollars: positive for a cost, negative for a
    saving."""

    period: str
    """The fiscal years the figure covers, as '2027-2036'."""
