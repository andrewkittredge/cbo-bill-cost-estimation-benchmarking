from langsmith.schemas import Example

from build_dataset.example.example_of import example_of
from build_dataset.find_cases.estimate import Estimate
from build_dataset.hugging_face.row_of import row_of
from build_dataset.reference.reference import Reference
from tests.sample_cbo import sample_cbo

CBO_URL = "https://www.cbo.gov/publication/1"
BILL_URL = "https://www.govinfo.gov/content/pkg/BILLS-119hr1ih/html/BILLS-119hr1ih.htm"
ESTIMATE = Estimate(
    title="H.R. 1, Sample Act",
    bill_number="H.R. 1",
    description="As passed by the House",
    cbo_url=CBO_URL,
    published="2026-07-17",
)


def test_row_holds_the_case_the_bill_and_cbos_estimate() -> None:
    """A row has the case's metadata, the inputs and CBO's estimate, flat."""
    cbo = sample_cbo()
    reference = Reference(cbo_url=CBO_URL, cbo=cbo, page="# H.R. 1, Sample Act")
    wanted = example_of("sample", ESTIMATE, BILL_URL, "A BILL", reference, 130)
    example = Example(dataset_id=wanted["id"], **wanted)

    row = row_of(example)

    assert row == {
        "id": "sample",
        "bill": "H.R. 1, Sample Act",
        "published": "2026-07-17",
        "question": wanted["inputs"]["question"],
        "bill_url": BILL_URL,
        "bill_text": "A BILL",
        "cbo_url": CBO_URL,
        "periods": ["2027", "2027-2031", "2027-2036"],
        "direct_spending": {"first": 8, "five": 60, "ten": 130},
        "revenues": {"first": None, "five": None, "ten": None},
        "deficit": {"first": 8, "five": 60, "ten": 130},
        "spending_subject_to_appropriation": {"first": 82, "five": 659, "ten": None},
        "cbo_page": "# H.R. 1, Sample Act",
    }
