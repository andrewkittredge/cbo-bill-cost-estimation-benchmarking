import pytest

from evals.cbo.judges.compare_models.at_a_glance_scores import at_a_glance_scores
from tests.sample_cbo import sample_cbo
from tests.sample_glance import sample_glance


def test_each_row_is_scored_over_the_longest_period_both_give():
    """Ten years where CBO gives them, five where it stops there."""
    cbo = sample_cbo()
    glance = sample_glance()
    scores = at_a_glance_scores(glance, cbo)
    by_key = {score["key"]: score for score in scores}
    assert by_key["direct_spending_error"]["score"] == pytest.approx(-30)
    assert "the first ten fiscal years" in by_key["direct_spending_error"]["comment"]
    assert by_key["deficit_error"]["score"] == pytest.approx(-32)
    assert by_key["spending_subject_to_appropriation_error"]["score"] == pytest.approx(-233)
    assert "the first five fiscal years" in by_key["spending_subject_to_appropriation_error"]["comment"]


def test_a_row_cbo_gives_no_figure_for_has_no_score():
    """Revenues, which the comparison could not read, are left out."""
    cbo = sample_cbo()
    glance = sample_glance()
    scores = at_a_glance_scores(glance, cbo)
    keys = [score["key"] for score in scores]
    assert "revenues_error" not in keys


def test_each_row_has_cbo_s_amount_and_the_agent_s():
    """Over the same period as the error, so the three can be read together."""
    cbo = sample_cbo()
    glance = sample_glance()
    scores = at_a_glance_scores(glance, cbo)
    by_key = {score["key"]: score["score"] for score in scores}
    assert by_key["direct_spending_cbo"] == 130
    assert by_key["direct_spending_agent"] == 100
    assert by_key["spending_subject_to_appropriation_cbo"] == 659
    assert by_key["spending_subject_to_appropriation_agent"] == 426
    assert "revenues_cbo" not in by_key
