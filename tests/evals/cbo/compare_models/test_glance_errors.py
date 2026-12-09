import pytest

from agent.estimate.at_a_glance import at_a_glance
from evals.cbo.compare_models.comparison import Comparison
from evals.cbo.compare_models.glance_errors import glance_errors
from tests.sample_comparison import sample_comparison
from tests.sample_estimate import sample_estimate


def test_each_row_is_scored_over_the_longest_period_both_give():
    """Ten years where both have them, five for spending subject to appropriation."""
    fields = sample_comparison()
    comparison = Comparison.model_validate(fields)
    estimate = sample_estimate()
    glance = at_a_glance(estimate)
    scores = glance_errors(glance, comparison)
    by_key = {score["key"]: score for score in scores}
    assert by_key["error_direct_spending"]["score"] == pytest.approx(-30)
    assert "the first ten fiscal years" in by_key["error_direct_spending"]["comment"]
    assert by_key["error_deficit"]["score"] == pytest.approx(-32)
    assert by_key["error_spending_subject_to_appropriation"]["score"] == pytest.approx(-233)
    assert "the first five fiscal years" in by_key["error_spending_subject_to_appropriation"]["comment"]


def test_a_row_cbo_gives_no_figure_for_has_no_score():
    """Revenues, which the comparison could not read, are left out."""
    fields = sample_comparison()
    comparison = Comparison.model_validate(fields)
    estimate = sample_estimate()
    glance = at_a_glance(estimate)
    scores = glance_errors(glance, comparison)
    keys = [score["key"] for score in scores]
    assert "error_revenues" not in keys
