from build_dataset.find_cases.bill_number import BILL_NUMBER
from build_dataset.find_cases.estimate import Estimate


def is_candidate(estimate: Estimate, known_urls: set[str]) -> bool:
    """Whether an estimate in CBO's list could become a case.

    Args:
        estimate: The estimate.
        known_urls: The pages of the estimates that already are cases.

    Returns:
        True for an estimate of one bill (its title starts with the bill's
        number) at a named stage (its description starts 'As') that is not
        a case yet.
    """
    number = BILL_NUMBER.fullmatch(estimate.bill_number)
    return (
        number is not None
        and estimate.title.startswith(estimate.bill_number + ", ")
        and estimate.description.lower().startswith("as ")
        and estimate.cbo_url not in known_urls
    )
