from common.at_a_glance.at_a_glance_table import AtAGlanceTable
from common.at_a_glance.windows import Windows


def sample_cbo() -> AtAGlanceTable:
    """CBO's At a Glance table for the sample bill.

    The ten-year amount of spending subject to appropriation is not
    estimated, and the bill loses revenues.
    """
    return AtAGlanceTable(
        periods=["2027", "2027-2031", "2027-2036"],
        direct_spending=Windows(first=8, five=60, ten=130),
        revenues=Windows(first=0, five=-5, ten=-11),
        spending_subject_to_appropriation=Windows(first=82, five=659, ten=None),
    )
