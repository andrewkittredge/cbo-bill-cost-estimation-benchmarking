from typing import Any

from evals.cbo.dataset.reference import Reference
from evals.cbo.dataset.reference_of import REFERENCE_ADAPTER
from evals.cbo.judges.compare_models.compare_models import compare_models
from tests.sample_answer import sample_answer
from tests.sample_cbo import sample_cbo

CBO_URL = "https://www.cbo.gov/publication/1"


def reference_outputs() -> dict[str, Any]:
    """CBO's estimate of the sample bill, as the dict LangSmith passes an evaluator."""
    cbo = sample_cbo()
    reference = Reference(cbo_url=CBO_URL, cbo=cbo, page="# H.R. 1, Sample Act")
    return REFERENCE_ADAPTER.dump_python(reference)


def test_the_first_feedback_is_the_two_boxes_side_by_side():
    """It has no score: its comment is the comparison as markdown."""
    outputs = sample_answer()
    reference = reference_outputs()
    scores = compare_models(outputs, reference)
    boxes, *_ = scores["results"]
    assert boxes["key"] == "at_a_glance"
    assert "score" not in boxes
    assert "| Direct Spending (Outlays) | 8 | 10 | 60 | 50 | 130 | 100 |" in boxes["comment"]


def test_each_row_of_at_a_glance_cbo_gives_is_scored():
    """After the boxes: the agent's amount, CBO's and the error, for each row CBO gives."""
    outputs = sample_answer()
    reference = reference_outputs()
    _, *scores = compare_models(outputs, reference)["results"]
    keys = [score["key"] for score in scores]
    assert keys == [
        "direct_spending_agent",
        "direct_spending_cbo",
        "direct_spending_error",
        "deficit_agent",
        "deficit_cbo",
        "deficit_error",
        "spending_subject_to_appropriation_agent",
        "spending_subject_to_appropriation_cbo",
        "spending_subject_to_appropriation_error",
    ]


def test_a_failed_run_is_not_compared():
    """LangSmith's outputs for a failed run give no score."""
    reference = reference_outputs()
    assert compare_models({"output": None}, reference) == {"results": []}
