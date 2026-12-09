import pytest

from agent.models.cost_estimate import CostEstimate
from agent.models.windows import Windows
from tests.sample_estimate import sample_estimate


def test_each_part_of_the_budget_is_added_up_over_the_three_periods():
    """Direct spending and revenues are summed, and the deficit is one less the other."""
    estimate = sample_estimate()
    glance = estimate.at_a_glance
    assert glance.direct_spending == Windows(first=10.0, five=50.0, ten=100.0)
    assert glance.revenues.ten == pytest.approx(2.0)
    assert glance.deficit.first == pytest.approx(9.8)
    assert glance.deficit.five == pytest.approx(49.0)
    assert glance.deficit.ten == pytest.approx(98.0)


def test_spending_subject_to_appropriation_is_not_estimated_over_ten_years():
    """Its outlays are given for the first year and the first five only."""
    estimate = sample_estimate()
    appropriated = estimate.at_a_glance.spending_subject_to_appropriation
    assert appropriated == Windows(first=67.0, five=426.0, ten=None)


def test_a_component_without_a_line_item_adds_nothing():
    """A component no analyst answered for leaves its part of the budget at zero."""
    estimate = sample_estimate()
    estimate.line_items = estimate.line_items[:1]
    assert estimate.at_a_glance.direct_spending == Windows(first=0.0, five=0.0, ten=0.0)
    assert estimate.component_total("survivor_benefits", 2027, 2036) is None


def test_a_component_s_amounts_are_added_up_over_a_period():
    """Only the fiscal years of the period count."""
    estimate = sample_estimate()
    assert estimate.component_total("geological_survey", 2027, 2031) == 426.0
    assert estimate.component_total("geological_survey", 2032, 2036) == 34.0


def test_an_estimate_written_out_has_its_at_a_glance_figures_and_reads_back():
    """The figures are part of what is saved, and are worked out again on reading."""
    estimate = sample_estimate()
    saved = estimate.model_dump()
    assert saved["at_a_glance"]["direct_spending"] == {"first": 10.0, "five": 50.0, "ten": 100.0}
    assert CostEstimate.model_validate(saved) == estimate
