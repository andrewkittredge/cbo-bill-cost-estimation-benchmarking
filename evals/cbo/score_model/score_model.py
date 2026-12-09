from typing import Any

from pydantic import validate_call

from evals.cbo.dataset.reference import Reference
from evals.cbo.run_model.answer import Answer
from evals.cbo.run_model.failed import Failed


@validate_call
def score_model(outputs: Answer | Failed, reference_outputs: Reference) -> list[dict[str, Any]]:
    """Score one model against CBO's figure: the eval's evaluator.

    - prediction_model, prediction_cbo: the two figures, in millions of dollars.
      They are not marks: as scores, each gets its own column in LangSmith.
    - error_absolute: the model's figure minus CBO's: above 0, the
      model is too high.
    - error_relative: that difference as a share of the size of CBO's
      figure: 0.25 is 25% too high, -0.5 half of CBO's.

    LangSmith passes dicts: pydantic (`validate_call`) builds the arguments
    from them.

    Args:
        outputs: What `run_model` returned, or `Failed` when it failed.
        reference_outputs: CBO's figure.

    Returns:
        The scores, each with a key and a score. None when the model did not
        end with a number: a call failed, the question was not answered with
        a formula, or a variable has no value.

    Raises:
        ValidationError: If the outputs are neither an `Answer` nor a
            `Failed`, or the reference outputs are not a `Reference`.
    """
    if isinstance(outputs, Failed) or outputs.millions is None:
        return []
    difference = outputs.millions - reference_outputs.cbo_millions
    size = abs(reference_outputs.cbo_millions)
    return [
        {"key": "prediction_model", "score": outputs.millions},
        {"key": "prediction_cbo", "score": reference_outputs.cbo_millions},
        {"key": "error_absolute", "score": difference},
        {"key": "error_relative", "score": difference / size},
    ]
