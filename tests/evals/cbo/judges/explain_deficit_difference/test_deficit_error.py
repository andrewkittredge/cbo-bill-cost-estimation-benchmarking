import pytest

from evals.cbo.dataset.reference.glance_row import GlanceRow
from evals.cbo.judges.explain_deficit_difference.deficit_error import deficit_error
from tests.sample_cbo import sample_cbo
from tests.sample_glance import sample_glance


def test_it_is_the_gap_between_the_two_deficits_over_ten_years_as_a_percentage_of_cbo_s():
    """The agent's 100 less 2 of revenues, against CBO's 130: 32 of 130, not -32."""
    cbo = sample_cbo()
    glance = sample_glance()
    assert deficit_error(cbo, glance) == pytest.approx(100 * 32 / 130)


def test_a_shorter_period_is_used_where_cbo_stops_there():
    """Five years: the agent's 50 less 1, against CBO's 60."""
    cbo = sample_cbo()
    cbo.deficit = GlanceRow(first=8, five=60, ten=None)
    glance = sample_glance()
    assert deficit_error(cbo, glance) == pytest.approx(100 * 11 / 60)


def test_it_is_not_negative_where_cbo_s_deficit_falls():
    """The agent's 98 against CBO's -130: 228 of 130."""
    cbo = sample_cbo()
    cbo.deficit = GlanceRow(first=-8, five=-60, ten=-130)
    glance = sample_glance()
    assert deficit_error(cbo, glance) == pytest.approx(100 * 228 / 130)


def test_there_is_none_where_cbo_s_deficit_is_zero():
    """Nothing is a percentage of zero."""
    cbo = sample_cbo()
    cbo.deficit = GlanceRow(first=0, five=0, ten=0)
    glance = sample_glance()
    assert deficit_error(cbo, glance) is None


def test_there_is_none_where_cbo_gives_no_deficit():
    """Nothing to take the agent's figure from."""
    cbo = sample_cbo()
    cbo.deficit = GlanceRow(first=None, five=None, ten=None)
    glance = sample_glance()
    assert deficit_error(cbo, glance) is None
