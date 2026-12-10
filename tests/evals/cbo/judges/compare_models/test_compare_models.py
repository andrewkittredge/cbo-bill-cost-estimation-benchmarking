from evals.cbo.judges.compare_models.compare_models import compare_models
from tests.sample_answer import sample_answer
from tests.sample_reference import sample_reference


def test_the_feedback_is_the_two_boxes_side_by_side():
    """It has no score: its comment is the comparison as markdown."""
    outputs = sample_answer()
    reference = sample_reference()
    feedback = compare_models(outputs, reference)
    [boxes] = feedback["results"]
    assert boxes["key"] == "at_a_glance"
    assert "score" not in boxes
    assert "| Direct Spending (Outlays) | 8 | 10 | 60 | 50 | 130 | 100 |" in boxes["comment"]


def test_a_failed_run_is_not_compared():
    """LangSmith's outputs for a failed run give no feedback."""
    reference = sample_reference()
    assert compare_models({"output": None}, reference) == {"results": []}
