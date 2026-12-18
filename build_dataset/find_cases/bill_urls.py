import re

from build_dataset.find_cases.estimate import Estimate

BILL_NUMBER = re.compile(r"(H\.R\.|S\.) (\d+)")
"""A bill's number, as CBO's list gives it: 'H.R. 2102' or 'S. 410'."""

KINDS = {"H.R.": "hr", "S.": "s"}
"""What govinfo.gov calls each kind of bill."""

INTRODUCED = {"H.R.": "ih", "S.": "is"}
"""What govinfo.gov calls the version of each kind of bill as introduced."""

STAGE = re.compile(r"(passed|reported) by the (House|Senate)", re.IGNORECASE)
"""The stage CBO scored the bill at, in the estimate's description."""

VERSIONS = {
    ("passed", "house"): "eh",
    ("passed", "senate"): "es",
    ("reported", "house"): "rh",
    ("reported", "senate"): "rs",
}
"""What govinfo.gov calls the version of the bill from each stage."""

URL = "https://www.govinfo.gov/content/pkg/BILLS-119{name}/html/BILLS-119{name}.htm"


def bill_urls(estimate: Estimate) -> list[str]:
    """Where govinfo.gov would publish the text of an estimate's bill.

    Args:
        estimate: An estimate of one bill of the 119th Congress.

    Returns:
        The address of the version CBO scored, when the estimate's
        description names its stage (reported by a committee, or passed by
        a chamber), then the address of the bill as introduced. Empty when
        the estimate has no bill number. govinfo.gov may publish neither.
    """
    number = BILL_NUMBER.fullmatch(estimate.bill_number)
    if number is None:
        return []
    kind, digits = number.groups()
    stage = STAGE.search(estimate.description)
    match stage:
        case None:
            versions = [INTRODUCED[kind]]
        case _:
            action, chamber = stage.groups()
            scored = VERSIONS[(action.lower(), chamber.lower())]
            versions = [scored, INTRODUCED[kind]]
    names = [f"{KINDS[kind]}{digits}{version}" for version in versions]
    return [URL.format(name=name) for name in names]
