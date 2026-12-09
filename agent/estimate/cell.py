def cell(content: str | float | None, unit: str = "") -> str:
    """Write one cell of a markdown table.

    Args:
        content: The cell's text, or a value. None: the cell is empty.
        unit: The value's unit, written after it.

    Returns:
        The text on one line, with the character that ends a cell escaped. A
        value is written with thousands separators, then its unit.
    """
    match content:
        case None:
            return ""
        case str():
            text = content
        case _:
            text = f"{content:,.10g} {unit}"
    one_line = " ".join(text.split())
    return one_line.replace("|", "\\|")
