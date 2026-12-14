from agent.models.at_a_glance_table import AtAGlanceTable
from agent.models.markdown.rows import ROWS
from evals.cbo.dataset.reference.cbo_glance import CboGlance
from evals.cbo.judges.explain_estimate_difference.agent_estimate import AgentEstimate


def agent_estimate_of(cbo: CboGlance, glance: AtAGlanceTable) -> AgentEstimate:
    """The agent's figure to set beside CBO's headline figure.

    The headline figure of a case is one of two of the box's figures (see
    `headline_of`, which picks it), and this picks the agent's the same way.

    Args:
        cbo: CBO's At a Glance box.
        glance: The agent's table.

    Returns:
        The agent's change in the deficit over its third column (ten
        years), where CBO's is not zero. Otherwise its spending subject to
        appropriation over its second (five years). With it, the row's
        label and the heading of that column of CBO's box.
    """
    match cbo.deficit.ten:
        case None | 0:
            return AgentEstimate(
                row=ROWS["spending_subject_to_appropriation"],
                period=cbo.periods[1],
                millions=glance.spending_subject_to_appropriation.five,
            )
        case _:
            return AgentEstimate(
                row=ROWS["deficit"],
                period=cbo.periods[2],
                millions=glance.deficit.ten,
            )
