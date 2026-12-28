import re
from datetime import datetime
from operator import attrgetter

from build_dataset.find_cases.bill_number import BILL_NUMBER
from build_dataset.find_cases.bill_status import BillStatus
from build_dataset.find_cases.estimate import Estimate

STAGE = re.compile(r"(introduced in|reported by|passed by) the (House|Senate)", re.IGNORECASE)
"""The stage CBO scored the bill at, in the estimate's description: 'As ordered
reported by the House Committee on Ways and Means on July 15, 2026'."""

SCORED_ON = re.compile(r"on (\w+ \d{1,2}, \d{4})")
"""The day the bill reached that stage, in the estimate's description."""

PRINTINGS = {
    ("introduced in", "house"): "Introduced in House",
    ("introduced in", "senate"): "Introduced in Senate",
    ("reported by", "house"): "Reported in House",
    ("reported by", "senate"): "Reported to Senate",
    ("passed by", "house"): "Engrossed in House",
    ("passed by", "senate"): "Engrossed in Senate",
}
"""What govinfo.gov calls the printing of a bill's text from each stage."""

CHAMBERS = {"H.R.": "House", "S.": "Senate"}
"""The chamber each kind of bill was introduced in."""

REPORTED = re.compile(r"reported", re.IGNORECASE)
"""A committee's step of reporting a bill, or ordering it reported: 'Ordered
to be Reported (Amended) by Voice Vote.'"""

AMENDED = re.compile(r"(?<!without )amend|substitute", re.IGNORECASE)
"""Such a step that changed the bill's text: '(Amended)', 'with an
amendment', 'in the Nature of a Substitute', but not 'without amendment'."""

URL = "https://www.govinfo.gov/content/pkg/{package}/html/{package}.htm"
"""Where govinfo.gov publishes a printing's text."""


def bill_url_of(estimate: Estimate, status: BillStatus) -> str | None:
    """Where govinfo.gov publishes the text CBO scored of an estimate's bill.

    Args:
        estimate: An estimate of one bill of the 119th Congress.
        status: What govinfo.gov's record says of the bill.

    Returns:
        The address of the printing from the stage the estimate's
        description names (introduced, reported by a committee, or passed
        by a chamber), dated on or after the day it names: an earlier one
        is of another committee's report. Where a committee reported the
        bill, or ordered it reported, without changing it and that printing
        is not published, the address of the text the committee took up,
        which is the same: the bill as introduced, or as the other chamber
        passed it. None when govinfo.gov publishes neither, or the
        description names no stage or no day: the text published is not
        the one CBO scored.
    """
    number = BILL_NUMBER.fullmatch(estimate.bill_number)
    stage = STAGE.search(estimate.description)
    day = SCORED_ON.search(estimate.description)
    if number is None or stage is None or day is None:
        return None
    scored_at = datetime.strptime(day.group(1), "%B %d, %Y")
    scored_on = scored_at.date().isoformat()
    step, chamber = stage.groups()
    stage_name = (step.lower(), chamber.lower())
    printing = PRINTINGS[stage_name]
    scored = [text for text in status.texts if text.kind == printing and text.day >= scored_on]
    reports = [action.text for action in status.actions if action.day == scored_on and REPORTED.search(action.text)]
    amended = [report for report in reports if AMENDED.search(report)]
    origin = CHAMBERS[number.group(1)]
    taken_up_as = f"Introduced in {origin}" if origin.lower() == stage_name[1] else f"Engrossed in {origin}"
    taken_up = [text for text in status.texts if text.kind == taken_up_as]
    match (scored, stage_name, reports, amended, taken_up):
        case ([_, *_], _, _, _, _):
            first = min(scored, key=attrgetter("day"))
            return URL.format(package=first.package)
        case ([], ("reported by", _), [_, *_], [], [text, *_]):
            return URL.format(package=text.package)
        case _:
            return None
