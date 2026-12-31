from common.at_a_glance.total_cost import total_cost
from tests.sample_cbo import sample_cbo
from tests.sample_glance import sample_glance


def test_a_table_cbo_estimates_over_ten_years_is_added_up_there():
    """All three rows come from the third column, the agent's too."""
    cbo = sample_cbo()
    cbo.spending_subject_to_appropriation.ten = 900.0
    agent = sample_glance().table
    assert total_cost(cbo, cbo) == 130 + 11 + 900
    assert total_cost(agent, cbo) == 100 - 2 + 460


def test_a_row_cbo_does_not_estimate_over_ten_years_sends_every_row_to_five():
    """Direct spending and revenues over ten years are not added to spending subject to appropriation over five."""
    cbo = sample_cbo()
    agent = sample_glance().table
    assert total_cost(cbo, cbo) == 60 + 5 + 659
    assert total_cost(agent, cbo) == 50 - 1 + 426


def test_a_row_cbo_estimates_over_neither_period_leaves_no_total():
    """Not for CBO, though the agent's column beside it adds up."""
    cbo = sample_cbo()
    cbo.direct_spending.five = None
    cbo.direct_spending.ten = None
    agent = sample_glance().table
    assert total_cost(cbo, cbo) is None
    assert total_cost(agent, cbo) == 50 - 1 + 426
