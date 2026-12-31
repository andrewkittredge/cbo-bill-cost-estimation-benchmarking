INSIGNIFICANT = 0.5
"""Below this many millions of dollars, either way, a cost estimate prints an
amount as an asterisk: between zero and $500,000."""

NOT_ESTIMATED = "not estimated"
"""What a cost estimate prints for an amount it does not give."""


def amount_text(amount: float | None) -> str:
    """Write an amount in millions of dollars as a cost estimate's tables do.

    Args:
        amount: The amount. None: it is not estimated.

    Returns:
        The amount to the nearest million, with thousands separators; '*'
        when it is between zero and half a million either way; 'not
        estimated' for None.
    """
    match amount:
        case None:
            return NOT_ESTIMATED
        case 0:
            return "0"
        case _ if abs(amount) < INSIGNIFICANT:
            return "*"
        case _:
            return f"{amount:,.0f}"
