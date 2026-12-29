from typing import Any

from build_dataset.example.case_example import CASE_EXAMPLE_ADAPTER, CaseExample
from build_dataset.example.inputs import Inputs
from build_dataset.example.lang_smith_example import lang_smith_example
from build_dataset.example.metadata import Metadata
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


def sample_example() -> CaseExample:
    """The example of the sample bill's case."""
    reference = sample_reference()
    return lang_smith_example(ESTIMATE, BILL_URL, "A BILL", reference, False)


def sample_example_dict() -> dict[str, Any]:
    """That example as the dict LangSmith makes one from."""
    example = sample_example()
    return CASE_EXAMPLE_ADAPTER.dump_python(example)


def test_the_id_is_the_estimates_example_id():
    """So the example can be found from its case's id."""
    example = sample_example()
    assert example.id == ESTIMATE.example_id


def test_the_inputs_are_the_bill_the_version_cbo_scored_and_the_text():
    """The version is as CBO's list describes it."""
    example = sample_example()
    assert example.inputs == Inputs(
        bill="H.R. 1, Sample Act",
        version="As reported by the House Committee on Ways and Means on July 15, 2026",
        bill_url=BILL_URL,
        bill_text="A BILL",
    )


def test_the_metadata_names_the_case_and_has_the_two_figures():
    """Its id, its bill, the day CBO published the estimate, the two figures LangSmith's table shows and where the second comes from."""
    example = sample_example()
    assert example.metadata == Metadata(
        case="hr-1-sample-act",
        bill="H.R. 1, Sample Act",
        published="2026-07-17",
        CBO_direct_spending=130,
        CBO_spending_subject_to_appropriation=659,
        specified_authorization=False,
    )


def test_the_outputs_have_the_two_figures_and_the_periods():
    """Each is a field of its own, beside CBO's estimate."""
    example = sample_example()
    outputs = example.outputs
    assert outputs.CBO_direct_spending == 130
    assert outputs.CBO_spending_subject_to_appropriation == 659
    assert outputs.periods == ["2027", "2027-2031", "2027-2036"]
    assert outputs.cbo_url == CBO_URL


def test_the_dict_has_what_langsmith_makes_an_example_from():
    """Its id, and its inputs, outputs and metadata as dicts."""
    example = sample_example_dict()
    assert example["id"] == ESTIMATE.example_id
    assert example["inputs"] == {
        "bill": "H.R. 1, Sample Act",
        "version": "As reported by the House Committee on Ways and Means on July 15, 2026",
        "bill_url": BILL_URL,
        "bill_text": "A BILL",
    }
    assert example["metadata"] == {
        "case": "hr-1-sample-act",
        "bill": "H.R. 1, Sample Act",
        "published": "2026-07-17",
        "CBO_direct_spending": 130,
        "CBO_spending_subject_to_appropriation": 659,
        "specified_authorization": False,
    }


def test_the_outputs_are_still_read_as_a_reference():
    """The three keys more do not stop the evaluator reading CBO's estimate."""
    example = sample_example_dict()
    read = REFERENCE_ADAPTER.validate_python(example["outputs"])
    assert read == sample_reference()
