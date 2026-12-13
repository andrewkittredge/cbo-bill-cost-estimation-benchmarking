from dataclasses import dataclass


@dataclass
class Headline:
    """The headline figure of a cost estimate."""

    # In millions of dollars: positive for a cost, negative for a saving.
    millions: float
    # The fiscal years it covers, as '2027-2036'.
    period: str
