from dataclasses import asdict

import pytest

from evals.cbo.dataset.reference import Reference
from evals.cbo.run_model.answer import Answer
from evals.cbo.score_model.score_model import score_model

REFERENCE = asdict(Reference(cbo_millions=100, cbo_url=""))


def scored(millions: float | None) -> dict[str, float]:
    """The scores of a model whose value is this many millions of dollars, by key."""
    answer = Answer(
        question_type="formula",
        reply="",
        formula="",
        value=millions,
        unit="million USD",
        millions=millions,
        nodes={},
        pages=[],
    )
    outputs = asdict(answer)
    scores = score_model(outputs, REFERENCE)
    return {score["key"]: score["score"] for score in scores}


def test_a_failed_run_has_no_scores():
    """LangSmith's outputs for a failed run give nothing to compare."""
    assert score_model({"output": None}, REFERENCE) == []


def test_a_model_without_a_value_has_no_scores():
    """A missing variable leaves no figure to compare."""
    assert scored(None) == {}


def test_the_figures_and_their_difference_are_scores():
    """Both figures, the model's minus CBO's, and that as a share of CBO's."""
    scores = scored(125)
    assert scores["prediction_model"] == 125
    assert scores["prediction_cbo"] == 100
    assert scores["error_absolute"] == 25
    assert scores["error_relative"] == pytest.approx(0.25)
