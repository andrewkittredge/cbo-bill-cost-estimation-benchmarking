from evals.cbo.dataset.find_cases.bill_urls import bill_urls
from evals.cbo.dataset.find_cases.estimate import Estimate

PKG = "https://www.govinfo.gov/content/pkg"


def estimate(bill_number: str, description: str) -> Estimate:
    """An estimate of a bill at a stage."""
    return Estimate(
        title=f"{bill_number}, An Act",
        bill_number=bill_number,
        description=description,
        cbo_url="https://www.cbo.gov/publication/1",
        published="2026-10-16",
    )


def test_a_house_bill_reported_in_the_senate_is_looked_for_as_reported_there_first():
    """The version is the reporting chamber's; the introduced one is the bill's own."""
    scored = estimate("H.R. 3872", "As ordered reported by the Senate Committee on Energy on June 10, 2026")
    assert bill_urls(scored) == [
        f"{PKG}/BILLS-119hr3872rs/html/BILLS-119hr3872rs.htm",
        f"{PKG}/BILLS-119hr3872ih/html/BILLS-119hr3872ih.htm",
    ]


def test_a_bill_passed_by_its_chamber_is_looked_for_as_engrossed_first():
    """'Passed' may be capitalized."""
    scored = estimate("S. 3041", "As Passed by the Senate on June 10, 2026")
    assert bill_urls(scored) == [
        f"{PKG}/BILLS-119s3041es/html/BILLS-119s3041es.htm",
        f"{PKG}/BILLS-119s3041is/html/BILLS-119s3041is.htm",
    ]


def test_with_no_stage_named_only_the_introduced_version_is_looked_for():
    """As for a bill modified by a rule."""
    scored = estimate("H.R. 2102", "As modified by H. Res. 1247")
    assert bill_urls(scored) == [f"{PKG}/BILLS-119hr2102ih/html/BILLS-119hr2102ih.htm"]


def test_an_estimate_of_no_bill_has_no_address():
    """Its bill number is empty."""
    assert bill_urls(estimate("", "As enacted")) == []
