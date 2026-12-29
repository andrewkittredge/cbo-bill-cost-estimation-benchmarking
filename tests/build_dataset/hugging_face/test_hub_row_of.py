from langsmith.schemas import Example

from build_dataset.example.case_example import CASE_EXAMPLE_ADAPTER
from build_dataset.example.lang_smith_example import lang_smith_example
from build_dataset.find_cases.estimate import Estimate
from build_dataset.hugging_face.hub_row import HubRow
from build_dataset.hugging_face.hub_row_of import hub_row_of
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
    """A row has the case's metadata, the inputs and CBO's estimate, its box nested."""
    cbo = sample_cbo()
    reference = Reference(cbo_url=CBO_URL, cbo=cbo, page="# H.R. 1, Sample Act")
    case_example = lang_smith_example(ESTIMATE, BILL_URL, "A BILL", reference, 130, False)
    wanted = CASE_EXAMPLE_ADAPTER.dump_python(case_example)
    example = Example(dataset_id=wanted["id"], **wanted)

    row = hub_row_of(example)

    assert row == HubRow(
        id="hr-1-sample-act",
        cbo_estimate_published="2026-07-17",
        bill="H.R. 1, Sample Act",
        bill_version="As passed by the House",
        bill_url=BILL_URL,
        bill_text="A BILL",
        cbo_estimate_url=CBO_URL,
        cbo_at_a_glance=cbo,
        cbo_estimate_text="# H.R. 1, Sample Act",
    )
