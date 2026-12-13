from evals.cbo.dataset.find_cases.headline import Headline
from evals.cbo.dataset.reference.cbo_glance import CboGlance


def headline_of(glance: CboGlance) -> Headline | None:
    """The headline figure of an estimate, from its At a Glance box.

    Args:
        glance: The box.

    Returns:
        The change in the deficit over the box's third column (ten years),
        when it is not zero. Otherwise the spending subject to appropriation
        over its second (five years), when that is not zero. None when both
        are zero, an asterisk or not estimated: the bill has no budgetary
        effect to predict.
    """
    deficit = glance.deficit.ten
    appropriated = glance.spending_subject_to_appropriation.five
    match (deficit, appropriated):
        case (float(millions), _) if millions != 0:
            return Headline(millions=millions, period=glance.periods[2])
        case (_, float(millions)) if millions != 0:
            return Headline(millions=millions, period=glance.periods[1])
        case _:
            return None
