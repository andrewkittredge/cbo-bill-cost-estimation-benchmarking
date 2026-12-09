def cell(text: str) -> str:
    """Write a text as one cell of a markdown table.

    Args:
        text: The cell's text.

    Returns:
        The text on one line, with the character that ends a cell escaped.
    """
    one_line = " ".join(text.split())
    return one_line.replace("|", "\\|")
