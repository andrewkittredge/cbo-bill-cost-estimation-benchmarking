from agent.estimate.amount_text import amount_text
from agent.estimate.periods import FIVE_YEARS, TEN_YEARS
from agent.estimate.window_total import window_total


def figure_row(label: str, by_year: dict[int, float], first_year: int) -> list[str]:
    """Write one row of the table of budgetary effects.

    Args:
        label: The row's label.
        by_year: The row's amount per fiscal year, in millions of dollars.
        first_year: The estimate's first fiscal year.

    Returns:
        The label, the amount for each of the ten years, then the totals of
        the first five and of all ten.
    """
    years = range(first_year, first_year + TEN_YEARS)
    cells = [amount_text(by_year.get(year, 0.0)) for year in years]
    five = window_total(by_year, first_year, FIVE_YEARS)
    ten = window_total(by_year, first_year, TEN_YEARS)
    return [label, *cells, amount_text(five), amount_text(ten)]
