from dataclasses import dataclass


@dataclass
class Windows:
    """One row of At a Glance: an amount over each of the estimate's three periods.

    In millions of dollars. None where the amount is not estimated.
    """

    # The estimate's first fiscal year.
    first: float | None
    # Its first five fiscal years.
    five: float | None
    # Its first ten.
    ten: float | None
