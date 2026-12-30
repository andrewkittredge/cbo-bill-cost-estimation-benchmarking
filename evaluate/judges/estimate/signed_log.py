import math

FLOOR = 0.5
"""The smallest amount told from nothing, in millions of dollars: CBO prints an
amount under half a million as an asterisk."""


def signed_log(amount: float) -> float:
    """Where an amount sits on a scale of factors of ten, either side of nothing.

    Args:
        amount: The amount, in millions of dollars.

    Returns:
        The base-10 logarithm of how many times `FLOOR` the amount's size
        is, with the amount's sign: 0 for an amount under `FLOOR` either
        way, 1 for 5, -2 for -50.
    """
    size = abs(amount)
    if size < FLOOR:
        return 0.0
    factor = size / FLOOR
    log = math.log10(factor)
    return math.copysign(log, amount)
