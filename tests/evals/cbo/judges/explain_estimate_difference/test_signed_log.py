import pytest

from evals.cbo.judges.explain_estimate_difference.signed_log import signed_log


def test_it_is_the_logarithm_of_how_many_times_half_a_million_the_amount_is():
    """5 is ten times half a million."""
    assert signed_log(5) == pytest.approx(1)


def test_it_has_the_amount_s_sign():
    """-50 is a hundred times half a million, the other way."""
    assert signed_log(-50) == pytest.approx(-2)


def test_an_amount_under_half_a_million_is_nothing():
    """Zero, and what CBO would print as an asterisk."""
    assert signed_log(0) == 0
    assert signed_log(-0.4) == 0
