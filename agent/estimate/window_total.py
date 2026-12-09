def window_total(by_year: dict[int, float], first_year: int, length: int) -> float:
    """Add up the amounts of the fiscal years of one period.

    Args:
        by_year: An amount per fiscal year.
        first_year: The period's first fiscal year.
        length: How many fiscal years it has.

    Returns:
        The total. A year with no amount counts as zero.
    """
    years = range(first_year, first_year + length)
    amounts = [by_year.get(year, 0.0) for year in years]
    return sum(amounts)
