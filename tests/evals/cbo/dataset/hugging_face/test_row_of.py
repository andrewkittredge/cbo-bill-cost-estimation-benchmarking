from langsmith.schemas import Example

from evals.cbo.dataset.cases.case import Case
from evals.cbo.dataset.example.example_of import example_of
from evals.cbo.dataset.hugging_face.row_of import row_of
from evals.cbo.dataset.reference.reference import Reference
from tests.sample_cbo import sample_cbo

CASE = Case(
    id="sample",
    bill="H.R. 1, Sample Act",
    question="?",
    bill_url="https://www.govinfo.gov/content/pkg/BILLS-119hr1ih/html/BILLS-119hr1ih.htm",
    cbo_millions=130,
    period="2027-2036",
    cbo_url="https://www.cbo.gov/publication/1",
    published="2026-07-17",
)


def test_row_holds_the_case_the_bill_and_cbos_estimate() -> None:
    """A row has the case's metadata, the inputs and CBO's estimate, flat."""
    cbo = sample_cbo()
    reference = Reference(cbo_url=CASE.cbo_url, cbo=cbo, page="# H.R. 1, Sample Act")
    wanted = example_of(CASE, "A BILL", reference)
    example = Example(dataset_id=wanted["id"], **wanted)

    row = row_of(example)

    assert row == {
        "id": "sample",
        "bill": "H.R. 1, Sample Act",
        "published": "2026-07-17",
        "question": "?",
        "bill_url": CASE.bill_url,
        "bill_text": "A BILL",
        "cbo_url": CASE.cbo_url,
        "periods": ["2027", "2027-2031", "2027-2036"],
        "direct_spending": {"first": 8, "five": 60, "ten": 130},
        "revenues": {"first": None, "five": None, "ten": None},
        "deficit": {"first": 8, "five": 60, "ten": 130},
        "spending_subject_to_appropriation": {"first": 82, "five": 659, "ten": None},
        "cbo_page": "# H.R. 1, Sample Act",
    }
