from evals.cbo.dataset.reference.cbo_glance import CboGlance
from evals.cbo.dataset.reference.glance_row import GlanceRow


def sample_cbo() -> CboGlance:
    """CBO's At a Glance box for the sample bill.

    The ten-year amount of spending subject to appropriation is not
    estimated, and no figure was read for revenues.
    """
    spending = GlanceRow(first=8, five=60, ten=130)
    return CboGlance(
        periods=["2027", "2027-2031", "2027-2036"],
        direct_spending=spending,
        revenues=GlanceRow(first=None, five=None, ten=None),
        deficit=spending,
        spending_subject_to_appropriation=GlanceRow(first=82, five=659, ten=None),
    )
