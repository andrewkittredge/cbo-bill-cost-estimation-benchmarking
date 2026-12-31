from common.at_a_glance.at_a_glance_table import AtAGlanceTable
from common.at_a_glance.column_cost import column_cost


def total_cost(table: AtAGlanceTable, cbo: AtAGlanceTable) -> float | None:
    """What a table says the bill costs in all: the figure the agent is scored on.

    Direct spending less revenues, plus spending subject to appropriation
    (`column_cost`), all three from one column: the longest period CBO
    estimates all three rows over. That is the third column (ten years), or
    the second (five years) where CBO gives no amount for one of the rows
    over ten, as it seldom does for spending subject to appropriation. No
    amount of another column is added in.

    Args:
        table: The table to add up: CBO's own, or the agent's.
        cbo: CBO's table, which says which column is read.

    Returns:
        The total, in millions of dollars. None where a row has no amount
        in that column: CBO estimates the three rows together over neither
        period, or the agent gave none.
    """
    cbo_ten = column_cost(
        cbo.direct_spending.ten,
        cbo.revenues.ten,
        cbo.spending_subject_to_appropriation.ten,
    )
    match cbo_ten:
        case None:
            return column_cost(
                table.direct_spending.five,
                table.revenues.five,
                table.spending_subject_to_appropriation.five,
            )
        case _:
            return column_cost(
                table.direct_spending.ten,
                table.revenues.ten,
                table.spending_subject_to_appropriation.ten,
            )
