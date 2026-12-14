import math

import pytest

from evals.cbo.judges.explain_estimate_difference.estimate_error import estimate_error


def test_it_is_the_logarithm_of_the_factor_between_the_two_figures():
    """The larger over the smaller."""
    expected = math.log10(130 / 98)
    assert estimate_error(130, 98) == pytest.approx(expected)


def test_too_much_by_a_factor_scores_as_too_little_by_it():
    """9.8 and 980 are each a factor of ten from 98."""
    assert estimate_error(9.8, 98) == pytest.approx(1)
    assert estimate_error(980, 98) == pytest.approx(1)


def test_the_factors_from_half_a_million_are_added_where_one_is_a_decrease():
    """98 against -130: each one's factor from half a million."""
    expected = math.log10(98 / 0.5) + math.log10(130 / 0.5)
    assert estimate_error(-130, 98) == pytest.approx(expected)


def test_the_agent_s_zero_counts_as_half_a_million():
    """Nothing against 98: a factor of 196."""
    expected = math.log10(98 / 0.5)
    assert estimate_error(98, 0) == pytest.approx(expected)
