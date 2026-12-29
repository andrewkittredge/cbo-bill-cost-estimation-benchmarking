from typing import Any

from evaluate.judges.dollars_text import dollars_text
from evaluate.judges.estimate_error import estimate_error
from evaluate.judges.figure import Figure


def figure_feedback(key: str, figure: Figure, comparison: str, explanation: str) -> list[dict[str, Any]]:
    """The feedback a run gets for one of the two figures it is scored on.

    Args:
        key: The feedback's key.
        figure: The figure: CBO's amount and the agent's.
        comparison: The two At a Glance tables side by side, as markdown.
        explanation: Claude's explanation of why the two amounts differ.

    Returns:
        The feedback, alone in a list: its score is how far the agent's
        amount is from CBO's (`estimate_error`), its comment, as markdown, a
        header with the row, the column and the two amounts, the two
        tables, then the explanation. An empty list where either side did
        not estimate the figure: there is no factor between an amount and
        none.
    """
    match (figure.cbo_millions, figure.agent_millions):
        case (float(cbo_millions), float(agent_millions)):
            error = estimate_error(cbo_millions, agent_millions)
            cbo_dollars = dollars_text(cbo_millions)
            agent_dollars = dollars_text(agent_millions)
            header = f"## {figure.row}, {figure.period}: CBO Estimate: {cbo_dollars} | LLM Analyst Estimate: {agent_dollars}"
            comment = f"{header}\n\n{comparison}\n\n{explanation}"
            return [{"key": key, "score": error, "comment": comment}]
        case _:
            return []
