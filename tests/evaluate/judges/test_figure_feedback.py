import math

import pytest

from evaluate.judges.figure import Figure
from evaluate.judges.figure_feedback import figure_feedback


def test_the_feedback_has_the_difference_and_the_explanation():
    """Its score is the logarithm of the factor, its comment the header, the tables, then the explanation."""
    figure = Figure(row="Direct Spending (Outlays)", period="2027-2036", cbo_millions=130.0, agent_millions=100.0)
    [feedback] = figure_feedback("direct_spending_difference", figure, "| the tables |", "Why.")
    assert feedback["key"] == "direct_spending_difference"
    expected = math.log10(130 / 100)
    assert feedback["score"] == pytest.approx(expected)
    header = "## Direct Spending (Outlays), 2027-2036: CBO Estimate: \\$130 million | LLM Analyst Estimate: \\$100 million"
    assert feedback["comment"] == f"{header}\n\n| the tables |\n\nWhy."


def test_a_figure_cbo_did_not_estimate_gets_no_feedback():
    """There is no factor between an amount and none."""
    figure = Figure(row="Direct Spending (Outlays)", period="2027-2036", cbo_millions=None, agent_millions=100.0)
    assert figure_feedback("direct_spending_difference", figure, "| the tables |", "Why.") == []


def test_a_figure_the_agent_did_not_give_gets_no_feedback():
    """The same the other way round."""
    figure = Figure(row="Direct Spending (Outlays)", period="2027-2036", cbo_millions=130.0, agent_millions=None)
    assert figure_feedback("direct_spending_difference", figure, "| the tables |", "Why.") == []
