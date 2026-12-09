from typing import Any

from agent.models.glance import Glance
from agent.models.windows import Windows
from evals.cbo.judges.compare_models.comparison import Comparison
from evals.cbo.judges.compare_models.glance_row import GlanceRow

# The rows of At a Glance, as both estimates name them.
ROWS = ("direct_spending", "revenues", "deficit", "spending_subject_to_appropriation")

# The box's periods, longest first, each with how a score's comment words it.
PERIODS = {
    "ten": "the first ten fiscal years",
    "five": "the first five fiscal years",
    "first": "the first fiscal year",
}


def glance_errors(glance: Glance, comparison: Comparison) -> list[dict[str, Any]]:
    """Score how far the agent's At a Glance figures are from CBO's.

    Args:
        glance: The agent's figures.
        comparison: Claude's reading of CBO's estimate, with CBO's figures.

    Returns:
        One score per row of the box, `error_` and the row's name: the
        agent's amount less CBO's, in millions of dollars, over the longest
        period both give. Its comment has the two amounts and the period. A
        row with no period both give has no score.
    """
    scores: list[dict[str, Any]] = []
    for row in ROWS:
        ours: Windows = getattr(glance, row)
        theirs: GlanceRow = getattr(comparison, row)
        for period, words in PERIODS.items():
            agent_amount: float | None = getattr(ours, period)
            cbo_amount: float | None = getattr(theirs, period)
            if agent_amount is None or cbo_amount is None:
                continue
            comment = f"""\
The agent's {agent_amount:,.1f} less CBO's {cbo_amount:,.1f}, in millions of \
dollars over {words}."""
            score = {"key": f"error_{row}", "score": agent_amount - cbo_amount, "comment": comment}
            scores.append(score)
            break
    return scores
