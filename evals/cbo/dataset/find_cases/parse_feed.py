from email.utils import parsedate_to_datetime
from xml.etree import ElementTree

from evals.cbo.dataset.find_cases.estimate import Estimate


def parse_feed(xml: str) -> list[Estimate]:
    """Read CBO's list of a Congress's cost estimates.

    Args:
        xml: The list, as cbo.gov publishes it: an `item` for each estimate,
            with its `Title`, `Date`, `Link`, `Description` and `Bill_Number`.

    Returns:
        The estimates, in the list's order (newest first), each with its
        line breaks and repeated spaces taken out.

    Raises:
        xml.etree.ElementTree.ParseError: If the text is not XML.
    """
    root = ElementTree.fromstring(xml)
    estimates: list[Estimate] = []
    for item in root.iter("item"):
        title_words = item.findtext("Title", "").split()
        description_words = item.findtext("Description", "").split()
        date = item.findtext("Date", "")
        published = parsedate_to_datetime(date)
        estimate = Estimate(
            title=" ".join(title_words),
            bill_number=item.findtext("Bill_Number", "").strip(),
            description=" ".join(description_words),
            cbo_url=item.findtext("Link", "").strip(),
            published=published.date().isoformat(),
        )
        estimates.append(estimate)
    return estimates
