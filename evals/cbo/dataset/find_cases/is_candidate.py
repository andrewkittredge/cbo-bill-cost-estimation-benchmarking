from evals.cbo.dataset.find_cases.bill_urls import BILL_NUMBER
from evals.cbo.dataset.find_cases.estimate import Estimate

# The first day an estimate may have been published. The agent's model was
# trained on text up to June 2026, so it cannot have read a later estimate.
SINCE = "2026-07-01"


def is_candidate(estimate: Estimate, known_urls: set[str]) -> bool:
    """Whether an estimate in CBO's list could become a case.

    Args:
        estimate: The estimate.
        known_urls: The pages of the estimates that already are cases.

    Returns:
        True for an estimate of one bill (its title starts with the bill's
        number) at a named stage (its description starts 'As'), published
        on or after `SINCE`, that is not a case yet.
    """
    number = BILL_NUMBER.fullmatch(estimate.bill_number)
    return (
        number is not None
        and estimate.title.startswith(estimate.bill_number + ", ")
        and estimate.description.lower().startswith("as ")
        and estimate.published >= SINCE
        and estimate.cbo_url not in known_urls
    )
