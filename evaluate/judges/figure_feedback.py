from typing import Any

from evaluate.judges.dollars_text import dollars_text
from evaluate.judges.estimate_error import estimate_error


def figure_feedback(
    key: str,
    figure: str,
    cbo_millions: float | None,
    agent_millions: float | None,
    comparison: str,
    explanation: str,
) -> list[dict[str, Any]]:
    """The feedback a run gets for one of the two figures it is scored on.

    Args:
        key: The feedback's key.
        figure: What the figure is of, its row and the heading of its column
            of CBO's table: 'Direct Spending (Outlays), 2027-2036'.
        cbo_millions: CBO's amount, in millions of dollars. None where CBO
            did not estimate it.
        agent_millions: The agent's amount in the same row and column of its
            own table. None where the agent gave none.
        comparison: The two At a Glance tables side by side, as markdown.
        explanation: Claude's explanation of why the two amounts differ.

    Returns:
        The feedback, alone in a list: its score is how far the agent's
        amount is from CBO's (`estimate_error`), its comment, as markdown, a
        header with the figure and the two amounts, the two tables, then
        the explanation. An empty list where either side did not estimate
        the figure: there is no factor between an amount and none.
    """
    match (cbo_millions, agent_millions):
        case (float(cbo), float(agent)):
            error = estimate_error(cbo, agent)
            cbo_dollars = dollars_text(cbo)
            agent_dollars = dollars_text(agent)
            header = f"## {figure}: CBO Estimate: {cbo_dollars} | LLM Analyst Estimate: {agent_dollars}"
            comment = f"{header}\n\n{comparison}\n\n{explanation}"
            return [{"key": key, "score": error, "comment": comment}]
        case _:
            return []
