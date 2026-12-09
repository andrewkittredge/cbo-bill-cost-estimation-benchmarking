def period_label(first_year: int, length: int) -> str:
    """Name a period of fiscal years as a cost estimate's column headings do.

    Args:
        first_year: The period's first fiscal year.
        length: How many fiscal years it has.

    Returns:
        '2027' for one year, '2027-2031' for several.
    """
    if length == 1:
        return str(first_year)
    last_year = first_year + length - 1
    return f"{first_year}-{last_year}"
