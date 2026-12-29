from at_a_glance.at_a_glance_table import AtAGlanceTable
from evaluate.judges.figure import Figure


def figures_of(cbo: AtAGlanceTable, agent: AtAGlanceTable) -> tuple[Figure, Figure]:
    """The two figures the agent is scored on, CBO's beside the agent's.

    `has_budgetary_effect`, which says whether an estimate becomes a case,
    goes by the same two.

    Args:
        cbo: CBO's At a Glance table.
        agent: The agent's.

    Returns:
        Direct spending under the third column (ten years), then spending
        subject to appropriation under the second (five years): CBO does
        not estimate that row over ten. Each has its row's label and the
        heading of that column of CBO's table.
    """
    direct = Figure(
        row="Direct Spending (Outlays)",
        period=cbo.periods[2],
        cbo_millions=cbo.direct_spending.ten,
        agent_millions=agent.direct_spending.ten,
    )
    appropriated = Figure(
        row="Spending Subject to Appropriation (Outlays)",
        period=cbo.periods[1],
        cbo_millions=cbo.spending_subject_to_appropriation.five,
        agent_millions=agent.spending_subject_to_appropriation.five,
    )
    return direct, appropriated
