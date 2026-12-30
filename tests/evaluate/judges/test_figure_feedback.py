import math

import pytest

from evaluate.judges.figure_feedback import figure_feedback

KEY = "direct_spending_difference"
FIGURE = "Direct Spending (Outlays), 2027-2036"


def test_the_feedback_has_the_difference_and_the_explanation():
    """Its score is the logarithm of the factor, its comment the header, the tables, then the explanation."""
    [feedback] = figure_feedback(KEY, FIGURE, 130.0, 100.0, "| the tables |", "Why.")
    assert feedback["key"] == KEY
    expected = math.log10(130 / 100)
    assert feedback["score"] == pytest.approx(expected)
    header = "## Direct Spending (Outlays), 2027-2036: CBO Estimate: \\$130 million | LLM Analyst Estimate: \\$100 million"
    assert feedback["comment"] == f"{header}\n\n| the tables |\n\nWhy."


def test_a_figure_cbo_did_not_estimate_gets_no_feedback():
    """There is no factor between an amount and none."""
    assert figure_feedback(KEY, FIGURE, None, 100.0, "| the tables |", "Why.") == []


def test_a_figure_the_agent_did_not_give_gets_no_feedback():
    """The same the other way round."""
    assert figure_feedback(KEY, FIGURE, 130.0, None, "| the tables |", "Why.") == []
