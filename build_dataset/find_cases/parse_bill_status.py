import re
from xml.etree import ElementTree

from build_dataset.find_cases.action import Action
from build_dataset.find_cases.bill_status import BillStatus
from build_dataset.find_cases.text_version import TextVersion

PACKAGE = re.compile(r"/pkg/([^/]+)/")
"""What govinfo.gov calls a printing, in the address of one of its files."""


def parse_bill_status(xml: bytes) -> BillStatus:
    """Read govinfo.gov's record of a bill.

    Args:
        xml: The record, as govinfo.gov publishes it: under `bill`, an
            `item` of `actions` for each step the bill took (its
            `actionDate` and `text`) and an `item` of `textVersions` for
            each printing of its text (its `type`, its `date` and the
            addresses of its files).

    Returns:
        The bill's steps and the printings of its text, in the record's
        order. A printing the record gives no file of is left out: its
        text is not published yet.

    Raises:
        xml.etree.ElementTree.ParseError: If the text is not XML.
    """
    root = ElementTree.fromstring(xml)
    actions: list[Action] = []
    for item in root.iterfind("bill/actions/item"):
        action = Action(day=item.findtext("actionDate", ""), text=item.findtext("text", ""))
        actions.append(action)
    texts: list[TextVersion] = []
    for item in root.iterfind("bill/textVersions/item"):
        url = item.findtext("formats/item/url", "")
        package = PACKAGE.search(url)
        if package is None:
            continue
        date = item.findtext("date", "")
        text = TextVersion(kind=item.findtext("type", ""), day=date[:10], package=package.group(1))
        texts.append(text)
    return BillStatus(actions=actions, texts=texts)
