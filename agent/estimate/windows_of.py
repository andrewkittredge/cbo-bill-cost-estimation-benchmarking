from agent.estimate.periods import FIVE_YEARS, TEN_YEARS
from agent.estimate.window_total import window_total
from agent.estimate.windows import Windows


def windows_of(by_year: dict[int, float], first_year: int) -> Windows:
    """Add an amount per fiscal year up over the estimate's three periods.

    Args:
        by_year: An amount per fiscal year.
        first_year: The estimate's first fiscal year.

    Returns:
        The totals for the first year, the first five and the first ten.
    """
    first = window_total(by_year, first_year, 1)
    five = window_total(by_year, first_year, FIVE_YEARS)
    ten = window_total(by_year, first_year, TEN_YEARS)
    return Windows(first, five, ten)
