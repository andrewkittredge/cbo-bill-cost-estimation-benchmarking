from evals.cbo.dataset.cases.case import Case
from evals.cbo.dataset.example.example_of import example_of
from evals.cbo.dataset.reference.reference import Reference
from evals.cbo.dataset.reference.reference_of import REFERENCE_ADAPTER
from tests.sample_cbo import sample_cbo

CBO_URL = "https://www.cbo.gov/publication/1"
CASE = Case(
    id="sample",
    bill="H.R. 1, Sample Act",
    question="?",
    bill_url="https://www.govinfo.gov/content/pkg/BILLS-119hr1ih/html/BILLS-119hr1ih.htm",
    cbo_millions=130,
    period="2027-2036",
    cbo_url=CBO_URL,
    published="",
)


def sample_reference() -> Reference:
    """CBO's estimate of the sample bill."""
    cbo = sample_cbo()
    return Reference(cbo_url=CBO_URL, cbo=cbo, page="# H.R. 1, Sample Act")


def test_the_outputs_have_the_headline_figure_and_the_periods():
    """Each is a key of its own, beside CBO's estimate."""
    reference = sample_reference()
    example = example_of(CASE, "A BILL", reference)
    outputs = example["outputs"]
    assert outputs["CBO_estimate"] == 130
    assert outputs["periods"] == ["2027", "2027-2031", "2027-2036"]
    assert outputs["cbo_url"] == CBO_URL


def test_the_outputs_are_still_read_as_a_reference():
    """The two keys more do not stop the report reading CBO's estimate."""
    reference = sample_reference()
    example = example_of(CASE, "A BILL", reference)
    read = REFERENCE_ADAPTER.validate_python(example["outputs"])
    assert read == reference
