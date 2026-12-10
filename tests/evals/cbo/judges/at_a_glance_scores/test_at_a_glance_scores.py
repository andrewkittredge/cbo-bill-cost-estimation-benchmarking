from typing import Any

import pytest

from evals.cbo.judges.at_a_glance_scores.at_a_glance_scores import at_a_glance_scores
from tests.sample_answer import sample_answer
from tests.sample_reference import sample_reference


def sample_scores() -> list[dict[str, Any]]:
    """The scores of the sample table against CBO's sample box."""
    outputs = sample_answer()
    reference = sample_reference()
    return at_a_glance_scores(outputs, reference)["results"]


def test_each_row_is_scored_over_the_longest_period_both_give():
    """Ten years where CBO gives them, five where it stops there."""
    scores = sample_scores()
    by_key = {score["key"]: score for score in scores}
    assert by_key["direct_spending_error"]["score"] == pytest.approx(-30)
    assert "the first ten fiscal years" in by_key["direct_spending_error"]["comment"]
    assert by_key["deficit_error"]["score"] == pytest.approx(-32)
    assert by_key["spending_subject_to_appropriation_error"]["score"] == pytest.approx(-233)
    assert "the first five fiscal years" in by_key["spending_subject_to_appropriation_error"]["comment"]


def test_each_row_cbo_gives_has_the_agent_s_amount_cbo_s_and_the_error():
    """A row's three are together; revenues, which CBO gives no figure for, are left out."""
    scores = sample_scores()
    keys = [score["key"] for score in scores]
    assert keys == [
        "direct_spending_agent",
        "direct_spending_cbo",
        "direct_spending_error",
        "deficit_agent",
        "deficit_cbo",
        "deficit_error",
        "spending_subject_to_appropriation_agent",
        "spending_subject_to_appropriation_cbo",
        "spending_subject_to_appropriation_error",
    ]


def test_the_amounts_are_over_the_same_period_as_the_error():
    """So the three can be read together."""
    scores = sample_scores()
    by_key = {score["key"]: score["score"] for score in scores}
    assert by_key["direct_spending_cbo"] == 130
    assert by_key["direct_spending_agent"] == 100
    assert by_key["spending_subject_to_appropriation_cbo"] == 659
    assert by_key["spending_subject_to_appropriation_agent"] == 426


def test_a_failed_run_is_not_scored():
    """LangSmith's outputs for a failed run give no score."""
    reference = sample_reference()
    assert at_a_glance_scores({"output": None}, reference) == {"results": []}
