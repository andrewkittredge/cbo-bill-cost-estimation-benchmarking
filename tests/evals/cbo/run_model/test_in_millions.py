import pytest

from evals.cbo.run_model.in_millions import in_millions


def test_millions_stay_as_they_are():
    """The unit the questions ask for is CBO's already."""
    assert in_millions(125, "million USD") == 125
    assert in_millions(125, "Millions of dollars") == 125


def test_scales_by_the_word_in_the_unit():
    """A unit that names another scale is converted from it."""
    assert in_millions(1.5, "Billions of dollars") == 1500
    assert in_millions(250, "thousand USD") == pytest.approx(0.25)


def test_plain_dollars_are_divided_down():
    """A unit with no scale word is dollars."""
    assert in_millions(125e6, "USD") == pytest.approx(125)
