from at_a_glance.at_a_glance_table import AtAGlanceTable


def has_budgetary_effect(table: AtAGlanceTable) -> bool:
    """Whether an estimate has a figure to predict, from its At a Glance table.

    The agent is scored on two of the table's figures: direct spending under
    its third column (ten years) and spending subject to appropriation under
    its second (five years).

    Args:
        table: The table.

    Returns:
        True when either of the two figures is not zero. False when both
        are zero, an asterisk or not estimated: the bill has no budgetary
        effect to predict.
    """
    direct = table.direct_spending.ten
    appropriated = table.spending_subject_to_appropriation.five
    return bool(direct) or bool(appropriated)
