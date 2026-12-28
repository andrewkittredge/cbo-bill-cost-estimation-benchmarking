import requests

from build_dataset.bill_text.bill_text_of import HEADERS, TIMEOUT
from build_dataset.find_cases.estimate import Estimate
from build_dataset.find_cases.parse_feed import parse_feed

FEED_URL = "https://www.cbo.gov/rss/119congress-cost-estimates.xml"
"""CBO's list of every cost estimate of the 119th Congress, as XML."""


def read_feed() -> list[Estimate]:
    """Read CBO's list of the 119th Congress's cost estimates from its website.

    One request from this machine: cbo.gov answers a script that asks for
    the list, though not one that asks for an estimate's page.

    Returns:
        The estimates, newest first.

    Raises:
        requests.RequestException: If the request fails or the site answers
            with an error.
        xml.etree.ElementTree.ParseError: If what came back is not XML.
    """
    response = requests.get(FEED_URL, headers=HEADERS, timeout=TIMEOUT)
    response.raise_for_status()
    return parse_feed(response.content)
