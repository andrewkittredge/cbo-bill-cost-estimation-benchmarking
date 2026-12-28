import requests

from build_dataset.bill_text.bill_text_of import HEADERS, TIMEOUT
from build_dataset.find_cases.bill_number import BILL_NUMBER
from build_dataset.find_cases.bill_status import BillStatus
from build_dataset.find_cases.estimate import Estimate
from build_dataset.find_cases.parse_bill_status import parse_bill_status

KINDS = {"H.R.": "hr", "S.": "s"}
"""What govinfo.gov calls each kind of bill."""

URL = "https://www.govinfo.gov/bulkdata/BILLSTATUS/{congress}/{kind}/BILLSTATUS-{congress}{kind}{digits}.xml"
"""Where govinfo.gov publishes its record of a bill of a Congress."""


def bill_status_of(estimate: Estimate, congress: int) -> BillStatus | None:
    """What govinfo.gov's record says of an estimate's bill.

    Args:
        estimate: An estimate of one bill.
        congress: The number of the bill's Congress, as 119.

    Returns:
        The bill's steps in Congress and the printings of its text
        (`parse_bill_status`), read with one request from this machine.
        None if the estimate has no bill number or govinfo.gov has no
        record of the bill.

    Raises:
        requests.RequestException: If the request fails or the site answers
            with an error other than that it has no such record.
        xml.etree.ElementTree.ParseError: If what came back is not XML.
    """
    number = BILL_NUMBER.fullmatch(estimate.bill_number)
    if number is None:
        return None
    kind, digits = number.groups()
    url = URL.format(congress=congress, kind=KINDS[kind], digits=digits)
    response = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
    match response.status_code:
        case 404:
            return None
        case _:
            response.raise_for_status()
            return parse_bill_status(response.content)
