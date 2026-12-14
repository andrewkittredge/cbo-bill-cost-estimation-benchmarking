from evals.cbo.judges.explain_estimate_difference.signed_log import signed_log


def estimate_error(cbo_millions: float, agent_millions: float) -> float:
    """How far the agent's figure is from CBO's, in factors of ten.

    Args:
        cbo_millions: CBO's figure, in millions of dollars.
        agent_millions: The agent's figure for the same row and column.

    Returns:
        The base-10 logarithm of the factor between the two, the larger
        over the smaller: never negative, 0 where they are the same, 0.3
        where one is twice the other, 1 where one is ten times the other.
        An amount under half a million dollars counts as half a million
        (see `signed_log`), so a zero has a factor too. Where one is an
        increase and the other a decrease, the logarithms of the two
        factors from half a million are added.
    """
    agent_log = signed_log(agent_millions)
    cbo_log = signed_log(cbo_millions)
    return abs(agent_log - cbo_log)
