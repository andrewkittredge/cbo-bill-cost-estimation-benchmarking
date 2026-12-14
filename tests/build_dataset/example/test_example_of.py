from typing import Any

from build_dataset.example.example_of import example_of
from build_dataset.find_cases.estimate import Estimate
from build_dataset.reference.reference import REFERENCE_ADAPTER, Reference
from tests.sample_cbo import sample_cbo

CBO_URL = "https://www.cbo.gov/publication/1"
BILL_URL = "https://www.govinfo.gov/content/pkg/BILLS-119hr1ih/html/BILLS-119hr1ih.htm"
ESTIMATE = Estimate(
    title="H.R. 1, Sample Act",
    bill_number="H.R. 1",
    description="As reported by the House Committee on Ways and Means on July 15, 2026",
    cbo_url=CBO_URL,
    published="2026-07-17",
)


def sample_reference() -> Reference:
    """CBO's estimate of the sample bill."""
    cbo = sample_cbo()
    return Reference(cbo_url=CBO_URL, cbo=cbo, page="# H.R. 1, Sample Act")


def sample_example() -> dict[str, Any]:
    """The example of the sample bill's case."""
    reference = sample_reference()
    return example_of("sample", ESTIMATE, BILL_URL, "A BILL", reference, 130)


def test_the_question_names_the_bill_and_the_version_cbo_scored():
    """The version starts in lower case, to follow the bill in the sentence."""
    example = sample_example()
    question = example["inputs"]["question"]
    assert "H.R. 1, Sample Act, as reported by the House Committee on Ways and Means" in question
    assert example["inputs"]["bill_url"] == BILL_URL
    assert example["inputs"]["bill_text"] == "A BILL"


def test_the_metadata_names_the_case():
    """Its id, its bill and the day CBO published the estimate."""
    example = sample_example()
    assert example["metadata"] == {
        "case": "sample",
        "bill": "H.R. 1, Sample Act",
        "published": "2026-07-17",
    }


def test_the_outputs_have_the_headline_figure_and_the_periods():
    """Each is a key of its own, beside CBO's estimate."""
    example = sample_example()
    outputs = example["outputs"]
    assert outputs["CBO_estimate"] == 130
    assert outputs["periods"] == ["2027", "2027-2031", "2027-2036"]
    assert outputs["cbo_url"] == CBO_URL


def test_the_outputs_are_still_read_as_a_reference():
    """The two keys more do not stop the report reading CBO's estimate."""
    example = sample_example()
    read = REFERENCE_ADAPTER.validate_python(example["outputs"])
    assert read == sample_reference()
