from evals.cbo.dataset.find_cases.estimate import Estimate
from evals.cbo.dataset.find_cases.parse_feed import parse_feed

FEED = """\
<?xml version="1.0"?>
<response><item key="0"><Title>S. 4448, Accelerating Broadband Permits Act of 2026</Title>\
<Date>Fri, 16 Oct 2026 10:02:00 -0400</Date><Link>https://www.cbo.gov/publication/62861</Link>\
<Description>As ordered reported by the Senate Committee on Commerce on
July 22, 2026
</Description><Bill_Number>S. 4448</Bill_Number></item>\
<item key="1"><Title>Legislation considered under suspension</Title>\
<Date>Fri, 11 Dec 2026 13:16:00 -0500</Date><Link>https://www.cbo.gov/publication/62901</Link>\
<Description>The Majority Leader announces bills.</Description><Bill_Number></Bill_Number></item>\
</response>"""


def test_each_item_is_an_estimate_with_its_line_breaks_taken_out():
    """The day is the one in the feed's own time zone; an item of no bill has no number."""
    first, second = parse_feed(FEED)
    assert first == Estimate(
        title="S. 4448, Accelerating Broadband Permits Act of 2026",
        bill_number="S. 4448",
        description="As ordered reported by the Senate Committee on Commerce on July 22, 2026",
        cbo_url="https://www.cbo.gov/publication/62861",
        published="2026-10-16",
    )
    assert second.bill_number == ""
    assert second.published == "2026-12-11"
