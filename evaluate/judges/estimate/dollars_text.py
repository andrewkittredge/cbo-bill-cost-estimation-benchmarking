from agent.subagents.step_4_writer.amount_text import INSIGNIFICANT, amount_text


def dollars_text(millions: float) -> str:
    r"""Write an amount as markdown, with its dollar sign and its unit.

    The dollar sign is escaped (`\$`), so that a page that renders math does
    not take the text between two amounts for a formula.

    Args:
        millions: The amount, in millions of dollars.

    Returns:
        The amount to the nearest million, '-' before the dollar sign when
        it is negative: '-\$1,234 million'. '*', as in the tables, when it
        is between zero and half a million either way.
    """
    size = abs(millions)
    text = amount_text(size)
    match millions:
        case _ if 0 < size < INSIGNIFICANT:
            return text
        case _ if millions < 0:
            return rf"-\${text} million"
        case _:
            return rf"\${text} million"
