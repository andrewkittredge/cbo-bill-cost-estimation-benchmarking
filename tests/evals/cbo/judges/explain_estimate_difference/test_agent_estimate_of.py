from evals.cbo.dataset.reference.glance_row import GlanceRow
from evals.cbo.judges.explain_estimate_difference.agent_estimate import AgentEstimate
from evals.cbo.judges.explain_estimate_difference.agent_estimate_of import (
    agent_estimate_of,
)
from tests.sample_cbo import sample_cbo
from tests.sample_glance import sample_glance


def test_it_is_the_deficit_over_ten_years_where_cbo_gives_one():
    """The agent's 100 of direct spending less 2 of revenues."""
    cbo = sample_cbo()
    glance = sample_glance()
    assert agent_estimate_of(cbo, glance) == AgentEstimate(
        row="Increase or Decrease (-) in the Deficit",
        period="2027-2036",
        millions=98,
    )


def test_it_is_appropriated_spending_over_five_years_where_cbo_s_deficit_is_zero():
    """The agent's 426, under the box's second column."""
    cbo = sample_cbo()
    cbo.deficit = GlanceRow(first=0, five=0, ten=0)
    glance = sample_glance()
    assert agent_estimate_of(cbo, glance) == AgentEstimate(
        row="Spending Subject to Appropriation (Outlays)",
        period="2027-2031",
        millions=426,
    )


def test_it_is_appropriated_spending_where_cbo_does_not_estimate_the_deficit():
    """Not estimated is no figure to set the agent's deficit beside."""
    cbo = sample_cbo()
    cbo.deficit = GlanceRow(first=None, five=None, ten=None)
    glance = sample_glance()
    estimate = agent_estimate_of(cbo, glance)
    assert estimate.millions == 426
