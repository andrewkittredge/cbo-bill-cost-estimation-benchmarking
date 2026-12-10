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


def glance_scores(glance: Glance, comparison: Comparison) -> list[dict[str, Any]]:
    """Score each row of At a Glance: CBO's amount, the agent's, and how far apart they are.

    Args:
        glance: The agent's figures.
        comparison: Claude's reading of CBO's estimate, with CBO's figures.

    Returns:
        Three scores per row of the box, in millions of dollars over the
        longest period CBO gives: the row's name and `_agent` (the agent's amount), the name and
        `_cbo` (CBO's) and the name and `_error` (the agent's less CBO's),
        so a row's three sort together. Each comment names the period. A row CBO gives
        no figure for has no scores.
    """
    scores: list[dict[str, Any]] = []
    for row in ROWS:
        ours: Windows = getattr(glance, row)
        theirs: GlanceRow = getattr(comparison, row)
        for period, words in PERIODS.items():
            agent_amount: float = getattr(ours, period)
            cbo_amount: float | None = getattr(theirs, period)
            if cbo_amount is None:
                continue
            comment = f"In millions of dollars over {words}."
            cbo = {"key": f"{row}_cbo", "score": cbo_amount, "comment": comment}
            agent = {"key": f"{row}_agent", "score": agent_amount, "comment": comment}
            error_comment = f"""\
The agent's {agent_amount:,.1f} less CBO's {cbo_amount:,.1f}, in millions of \
dollars over {words}."""
            error = {
                "key": f"{row}_error",
                "score": agent_amount - cbo_amount,
                "comment": error_comment,
            }
            scores.extend([agent, cbo, error])
            break
    return scores
