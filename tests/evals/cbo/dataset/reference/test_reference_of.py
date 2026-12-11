import uuid
from unittest.mock import Mock

import pytest
from langsmith.schemas import Example

from evals.cbo.dataset.cases.case import Case
from evals.cbo.dataset.reference import reference_of as reference_of_module
from evals.cbo.dataset.reference.cbo_glance import CboGlance
from evals.cbo.dataset.reference.glance_row import GlanceRow
from evals.cbo.dataset.reference.reference import Reference
from evals.cbo.dataset.reference.reference_of import REFERENCE_ADAPTER, reference_of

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


def sample_reference(cbo_url: str) -> Reference:
    """CBO's estimate of the sample bill, with only direct spending."""
    spending = GlanceRow(first=8, five=60, ten=130)
    nothing = GlanceRow(first=0, five=0, ten=0)
    cbo = CboGlance(
        periods=["2027", "2027-2031", "2027-2036"],
        direct_spending=spending,
        revenues=nothing,
        deficit=spending,
        spending_subject_to_appropriation=nothing,
    )
    return Reference(cbo_url=cbo_url, cbo=cbo, page="# H.R. 1, Sample Act")


def saved_example(cbo_url: str) -> Example:
    """The case's example as LangSmith holds it, read from this page."""
    reference = sample_reference(cbo_url)
    outputs = REFERENCE_ADAPTER.dump_python(reference)
    return Example(id=uuid.uuid4(), dataset_id=uuid.uuid4(), inputs={}, outputs=outputs)


def test_an_estimate_already_read_from_the_case_s_page_is_kept(monkeypatch: pytest.MonkeyPatch):
    """CBO's website is not read again."""
    read = Mock()
    monkeypatch.setattr(reference_of_module, "read_cbo", read)
    saved = saved_example(CBO_URL)
    assert reference_of(CASE, saved) == sample_reference(CBO_URL)
    read.assert_not_called()


def test_a_new_case_s_estimate_is_read_from_cbo_s_website(monkeypatch: pytest.MonkeyPatch):
    """So is one whose page changed, or whose example has no page yet."""
    reference = sample_reference(CBO_URL)
    read = Mock(return_value=reference)
    monkeypatch.setattr(reference_of_module, "read_cbo", read)
    assert reference_of(CASE, None) == reference
    moved = saved_example("https://www.cbo.gov/publication/2")
    assert reference_of(CASE, moved) == reference
    pageless = saved_example(CBO_URL)
    assert pageless.outputs is not None
    del pageless.outputs["page"]
    assert reference_of(CASE, pageless) == reference
    assert read.call_count == 3
    read.assert_called_with("H.R. 1, Sample Act", CBO_URL)
