import re

# The words a unit names its scale with, and how many millions each is.
SCALES = {"thousand": 1e-3, "million": 1.0, "billion": 1e3, "trillion": 1e6}
SCALE_WORD = re.compile(r"(thousand|million|billion|trillion)", re.IGNORECASE)

# How many millions one dollar is: the scale of a unit that names none.
DOLLARS = 1e-6


def in_millions(value: float, unit: str) -> float:
    """Convert a model's value to millions of dollars, the unit CBO reports in.

    A model's unit is free text ('million USD', 'millions of dollars',
    'USD'), so the scale is read from the word in it. The questions ask for
    millions, so this usually changes nothing. A unit that abbreviates its
    scale ('$M') is taken as plain dollars.

    Args:
        value: The model's value.
        unit: Its unit.

    Returns:
        The value in millions of dollars.
    """
    word = SCALE_WORD.search(unit)
    if word is None:
        return value * DOLLARS
    scale = word.group(1).lower()
    return value * SCALES[scale]
