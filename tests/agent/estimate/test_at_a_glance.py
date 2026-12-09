import pytest

from agent.estimate.at_a_glance import at_a_glance
from agent.estimate.windows import Windows
from tests.sample_estimate import sample_estimate


def test_each_part_of_the_budget_is_added_up_over_the_three_periods():
    """Direct spending and revenues are summed, and the deficit is one less the other."""
    estimate = sample_estimate()
    glance = at_a_glance(estimate)
    assert glance.direct_spending == Windows(10.0, 50.0, 100.0)
    assert glance.revenues == Windows(pytest.approx(0.2), pytest.approx(1.0), pytest.approx(2.0))
    assert glance.deficit == Windows(pytest.approx(9.8), pytest.approx(49.0), pytest.approx(98.0))


def test_spending_subject_to_appropriation_is_not_estimated_over_ten_years():
    """Its outlays are given for the first year and the first five only."""
    estimate = sample_estimate()
    glance = at_a_glance(estimate)
    assert glance.spending_subject_to_appropriation == Windows(67.0, 426.0, None)


def test_a_component_without_a_line_item_adds_nothing():
    """A component no analyst answered for leaves its part of the budget at zero."""
    estimate = sample_estimate()
    estimate.line_items = estimate.line_items[:1]
    glance = at_a_glance(estimate)
    assert glance.direct_spending == Windows(0.0, 0.0, 0.0)
    assert glance.deficit == Windows(0.0, 0.0, 0.0)
