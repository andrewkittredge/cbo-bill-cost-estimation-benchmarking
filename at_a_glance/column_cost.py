def column_cost(direct: float | None, revenues: float | None, appropriated: float | None) -> float | None:
    """What one column of an At a Glance table says the bill costs in all.

    Args:
        direct: The column's direct spending, in millions of dollars. None
            where it is not estimated.
        revenues: Its revenues, in the same way.
        appropriated: Its spending subject to appropriation, in the same way.

    Returns:
        Direct spending less revenues, plus spending subject to
        appropriation: a loss of revenues adds to the cost, as an increase
        in spending does. None where one of the three is not estimated.
    """
    match (direct, revenues, appropriated):
        case (float(spent), float(raised), float(appropriations)):
            return spent - raised + appropriations
        case _:
            return None
