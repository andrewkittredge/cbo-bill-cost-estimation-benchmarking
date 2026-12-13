from agent.models.at_a_glance_table import AtAGlanceTable
from evals.cbo.dataset.reference.cbo_glance import CboGlance

# The box's periods, longest first.
PERIODS = ("ten", "five", "first")


def deficit_error(cbo: CboGlance, glance: AtAGlanceTable) -> float | None:
    """How far the agent's change in the deficit is from CBO's.

    Args:
        cbo: CBO's figures.
        glance: The agent's table.

    Returns:
        The gap between the agent's deficit and CBO's, whichever is the
        larger, as a percentage of CBO's: never negative, and 100 where the
        agent's is nothing or twice CBO's. Over the longest period CBO gives
        a deficit for. None if CBO gives none, or gives zero (an asterisk),
        which nothing is a percentage of.
    """
    ours = glance.deficit
    theirs = cbo.deficit
    for period in PERIODS:
        agent_amount: float = getattr(ours, period)
        cbo_amount: float | None = getattr(theirs, period)
        match cbo_amount:
            case None:
                continue
            case 0:
                return None
            case _:
                gap = abs(agent_amount - cbo_amount)
                size = abs(cbo_amount)
                return 100 * gap / size
    return None
