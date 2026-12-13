from evals.cbo.dataset.find_cases.headline import Headline
from evals.cbo.dataset.find_cases.headline_of import headline_of
from evals.cbo.dataset.reference.cbo_glance import CboGlance
from evals.cbo.dataset.reference.glance_row import GlanceRow

ZERO = GlanceRow(first=0, five=0, ten=0)


def glance(deficit: GlanceRow, appropriated: GlanceRow) -> CboGlance:
    """A box with the given deficit and spending subject to appropriation."""
    return CboGlance(
        periods=["2027", "2027-2031", "2027-2036"],
        direct_spending=deficit,
        revenues=ZERO,
        deficit=deficit,
        spending_subject_to_appropriation=appropriated,
    )


def test_the_headline_is_the_ten_year_deficit_when_there_is_one():
    """A saving is negative, and the spending subject to appropriation is passed over."""
    deficit = GlanceRow(first=0, five=-20, ten=-41)
    appropriated = GlanceRow(first=0, five=40, ten=40)
    assert headline_of(glance(deficit, appropriated)) == Headline(-41, "2027-2036")


def test_without_a_deficit_it_is_the_five_year_spending_subject_to_appropriation():
    """Its ten-year column is often 'not estimated'."""
    appropriated = GlanceRow(first=1, five=14, ten=None)
    assert headline_of(glance(ZERO, appropriated)) == Headline(14, "2027-2031")


def test_a_box_of_zeros_has_no_headline():
    """An asterisk is read as 0, so a negligible effect has none either."""
    appropriated = GlanceRow(first=0, five=0, ten=None)
    assert headline_of(glance(ZERO, appropriated)) is None
