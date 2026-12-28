from build_dataset.find_cases.action import Action
from build_dataset.find_cases.bill_status import BillStatus
from build_dataset.find_cases.bill_url_of import bill_url_of
from build_dataset.find_cases.estimate import Estimate
from build_dataset.find_cases.text_version import TextVersion

PKG = "https://www.govinfo.gov/content/pkg"
INTRODUCED = TextVersion(kind="Introduced in House", day="2025-03-14", package="BILLS-119hr2102ih")
ORDERED = "As ordered reported by the House Committee on Ways and Means on July 22, 2026"


def estimate(bill_number: str, description: str) -> Estimate:
    """An estimate of a bill at a stage."""
    return Estimate(
        title=f"{bill_number}, An Act",
        bill_number=bill_number,
        description=description,
        cbo_url="https://www.cbo.gov/publication/1",
        published="2026-10-16",
    )


def ordered(text: str) -> Action:
    """What a committee did on the day the estimate's description names."""
    return Action(day="2026-07-22", text=text)


def test_the_address_is_of_the_printing_from_the_stage_cbo_scored():
    """The report is printed after the committee orders it; the bill as introduced is passed over."""
    reported = TextVersion(kind="Reported in House", day="2026-09-08", package="BILLS-119hr2102rh")
    action = ordered("Ordered to be Reported (Amended) by Voice Vote.")
    status = BillStatus(actions=[action], texts=[reported, INTRODUCED])
    scored = estimate("H.R. 2102", ORDERED)
    assert bill_url_of(scored, status) == f"{PKG}/BILLS-119hr2102rh/html/BILLS-119hr2102rh.htm"


def test_a_printing_from_before_the_day_cbo_names_is_of_another_report():
    """Another committee reported the bill a year before, and this one changed it."""
    earlier = TextVersion(kind="Reported in House", day="2025-09-17", package="BILLS-119hr2102rh")
    action = ordered("Ordered to be Reported in the Nature of a Substitute by the Yeas and Nays: 25 - 18.")
    status = BillStatus(actions=[action], texts=[earlier, INTRODUCED])
    assert bill_url_of(estimate("H.R. 2102", ORDERED), status) is None


def test_a_bill_changed_in_committee_has_no_address_until_its_report_is_printed():
    """The bill as introduced is not the text CBO scored."""
    action = ordered("Ordered to be Reported (Amended) by the Yeas and Nays: 42 - 0.")
    status = BillStatus(actions=[action], texts=[INTRODUCED])
    assert bill_url_of(estimate("H.R. 2102", ORDERED), status) is None


def test_a_bill_reported_as_it_was_introduced_is_read_as_introduced():
    """The committee changed nothing, so the two texts are the same."""
    action = ordered("Ordered to be Reported by the Yeas and Nays: 48 - 0.")
    status = BillStatus(actions=[action], texts=[INTRODUCED])
    scored = estimate("H.R. 2102", ORDERED)
    assert bill_url_of(scored, status) == f"{PKG}/BILLS-119hr2102ih/html/BILLS-119hr2102ih.htm"


def test_a_bill_the_other_chamber_reports_unchanged_is_read_as_passed_by_its_own():
    """A Senate committee takes up a House bill as the House passed it, not as introduced."""
    passed = TextVersion(kind="Engrossed in House", day="2026-05-04", package="BILLS-119hr2102eh")
    text = "Committee on Veterans' Affairs. Ordered to be reported without amendment favorably."
    status = BillStatus(actions=[ordered(text)], texts=[passed, INTRODUCED])
    scored = estimate("H.R. 2102", "As ordered reported by the Senate Committee on Veterans' Affairs on July 22, 2026")
    assert bill_url_of(scored, status) == f"{PKG}/BILLS-119hr2102eh/html/BILLS-119hr2102eh.htm"


def test_with_no_step_of_the_committee_s_on_that_day_there_is_no_address():
    """Nothing says the committee left the bill as it was."""
    status = BillStatus(actions=[], texts=[INTRODUCED])
    assert bill_url_of(estimate("H.R. 2102", ORDERED), status) is None


def test_a_bill_passed_by_its_chamber_is_read_as_engrossed():
    """'Passed' may be capitalized."""
    passed = TextVersion(kind="Engrossed in Senate", day="2026-06-10", package="BILLS-119s3041es")
    introduced = TextVersion(kind="Introduced in Senate", day="2025-10-23", package="BILLS-119s3041is")
    status = BillStatus(actions=[], texts=[passed, introduced])
    scored = estimate("S. 3041", "As Passed by the Senate on June 10, 2026")
    assert bill_url_of(scored, status) == f"{PKG}/BILLS-119s3041es/html/BILLS-119s3041es.htm"


def test_with_no_stage_named_there_is_no_address():
    """As for a bill modified by a rule: no printing is of that text."""
    status = BillStatus(actions=[], texts=[INTRODUCED])
    assert bill_url_of(estimate("H.R. 2102", "As modified by H. Res. 1247"), status) is None
