from build_dataset.find_cases.action import Action
from build_dataset.find_cases.bill_status import BillStatus
from build_dataset.find_cases.parse_bill_status import parse_bill_status
from build_dataset.find_cases.text_version import TextVersion

RECORD = b"""\
<?xml version="1.0" encoding="utf-8" standalone="no"?>
<billStatus><bill><number>2102</number>
<actions>
<item><actionDate>2026-07-22</actionDate><text>Ordered to be Reported (Amended) by Voice Vote.</text><type>Committee</type></item>
<item><actionDate>2025-03-14</actionDate><text>Introduced in House</text><type>IntroReferral</type></item>
</actions>
<textVersions>
<item><type>Reported in House</type><date>2026-09-08T04:00:00Z</date><formats/></item>
<item><type>Introduced in House</type><date>2025-03-14T04:00:00Z</date><formats><item>\
<url>https://www.govinfo.gov/content/pkg/BILLS-119hr2102ih/xml/BILLS-119hr2102ih.xml</url></item></formats></item>
</textVersions>
</bill></billStatus>"""


def test_the_record_s_steps_and_printings_are_read():
    """A printing with no file is left out: its text is not published yet."""
    assert parse_bill_status(RECORD) == BillStatus(
        actions=[
            Action(day="2026-07-22", text="Ordered to be Reported (Amended) by Voice Vote."),
            Action(day="2025-03-14", text="Introduced in House"),
        ],
        texts=[TextVersion(kind="Introduced in House", day="2025-03-14", package="BILLS-119hr2102ih")],
    )
