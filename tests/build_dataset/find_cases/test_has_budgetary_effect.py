from at_a_glance.at_a_glance_table import AtAGlanceTable
from at_a_glance.windows import Windows
from build_dataset.find_cases.has_budgetary_effect import has_budgetary_effect

ZERO = Windows(first=0, five=0, ten=0)


def table(direct: Windows, revenues: Windows, appropriated: Windows) -> AtAGlanceTable:
    """A table with these rows."""
    return AtAGlanceTable(
        periods=["2027", "2027-2031", "2027-2036"],
        direct_spending=direct,
        revenues=revenues,
        spending_subject_to_appropriation=appropriated,
    )


def test_direct_spending_over_ten_years_is_an_effect():
    """Whatever the other rows hold."""
    direct = Windows(first=0, five=-20, ten=-41)
    assert has_budgetary_effect(table(direct, ZERO, ZERO))


def test_appropriated_spending_over_five_years_is_an_effect():
    """CBO does not estimate that row over ten."""
    appropriated = Windows(first=1, five=14, ten=None)
    assert has_budgetary_effect(table(ZERO, ZERO, appropriated))


def test_a_table_of_zeros_has_no_effect():
    """Not estimated counts as none."""
    appropriated = Windows(first=0, five=0, ten=None)
    assert not has_budgetary_effect(table(ZERO, ZERO, appropriated))


def test_revenues_alone_are_no_effect():
    """The agent is not scored on them."""
    revenues = Windows(first=-10, five=-300, ten=-648)
    assert not has_budgetary_effect(table(ZERO, revenues, ZERO))
