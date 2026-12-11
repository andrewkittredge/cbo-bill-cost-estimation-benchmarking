from agent.models.at_a_glance_table import AtAGlanceTable
from evals.cbo.dataset.reference.cbo_glance import CboGlance
from evals.cbo.judges.at_a_glance_scores.at_a_glance_scores import PERIODS


def deficit_error(cbo: CboGlance, glance: AtAGlanceTable) -> float | None:
    """How far the agent's change in the deficit is from CBO's.

    Args:
        cbo: CBO's figures.
        glance: The agent's table.

    Returns:
        The gap between the agent's deficit and CBO's, whichever is the
        larger: never negative. In millions of dollars over the longest
        period CBO gives a deficit for. None if CBO gives none.
    """
    ours = glance.deficit
    theirs = cbo.deficit
    for period in PERIODS:
        agent_amount: float = getattr(ours, period)
        cbo_amount: float | None = getattr(theirs, period)
        if cbo_amount is not None:
            return abs(agent_amount - cbo_amount)
    return None
