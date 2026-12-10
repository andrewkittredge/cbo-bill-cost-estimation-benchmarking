from typing import Any

from pydantic import validate_call

from evals.cbo.dataset.reference import Reference
from evals.cbo.judges.compare_models.at_a_glance_scores import at_a_glance_scores
from evals.cbo.judges.compare_models.comparison_markdown import comparison_markdown
from evals.cbo.run_model.answer import Answer
from evals.cbo.run_model.failed import Failed

# What the evaluator returns when there is nothing to compare.
NO_SCORES: dict[str, Any] = {"results": []}

# The key of the feedback whose comment is the two boxes side by side.
KEY = "at_a_glance"


@validate_call
def compare_models(outputs: Answer | Failed, reference_outputs: Reference) -> dict[str, Any]:
    """Set CBO's At a Glance figures beside the agent's: the eval's evaluator.

    CBO's figures are the example's reference output, read from cbo.gov
    when the dataset was built (`sync_dataset`), so nothing is fetched and
    Claude is not called here. The feedback `at_a_glance` has no score: its
    comment is the two boxes side by side, as markdown (see
    `comparison_markdown`). Then three scores per row of the box: the
    agent's amount, CBO's, and the agent's less CBO's (see `at_a_glance_scores`).

    LangSmith passes dicts: pydantic (`validate_call`) builds the arguments
    from them.

    Args:
        outputs: What `run_model` returned, or `Failed` when it failed.
        reference_outputs: CBO's estimate.

    Returns:
        The scores, as LangSmith's {"results": [...]}: none when the run
        failed.

    Raises:
        ValidationError: If the outputs are neither an `Answer` nor a
            `Failed`, or the reference outputs are not a `Reference`.
    """
    if isinstance(outputs, Failed):
        return NO_SCORES
    cbo = reference_outputs.cbo
    markdown = comparison_markdown(cbo, outputs.glance)
    boxes = {"key": KEY, "comment": markdown}
    scores = at_a_glance_scores(outputs.glance, cbo)
    return {"results": [boxes, *scores]}
