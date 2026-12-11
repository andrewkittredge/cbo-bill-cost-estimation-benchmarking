from typing import Any

from pydantic import validate_call

from agent.models.markdown.rows import ROWS
from agent.models.windows import Windows
from evals.cbo.dataset.reference.glance_row import GlanceRow
from evals.cbo.dataset.reference.reference import Reference
from evals.cbo.run_model.answer import Answer
from evals.cbo.run_model.failed import Failed

# The box's periods, longest first, each with how a score's comment words it.
PERIODS = {
    "ten": "the first ten fiscal years",
    "five": "the first five fiscal years",
    "first": "the first fiscal year",
}


@validate_call
def at_a_glance_scores(outputs: Answer | Failed, reference_outputs: Reference) -> dict[str, Any]:
    """Score each row of At a Glance: an evaluator of the eval.

    CBO's figures are the example's reference output, so nothing is fetched
    and Claude is not called here. LangSmith passes dicts: pydantic
    (`validate_call`) builds the arguments from them.

    Args:
        outputs: What `run_model` returned, or `Failed` when it failed.
        reference_outputs: CBO's estimate.

    Returns:
        The scores, as LangSmith's {"results": [...]}: three per row of the
        box, in millions of dollars over the longest period CBO gives. They
        are the row's name and `_agent` (the agent's amount), the name and
        `_cbo` (CBO's) and the name and `_error` (the agent's less CBO's),
        so a row's three sort together. Each comment names the period. A
        row CBO gives no figure for has no scores, and a run that failed
        has none at all.

    Raises:
        ValidationError: If the outputs are neither an `Answer` nor a
            `Failed`, or the reference outputs are not a `Reference`.
    """
    scores: list[dict[str, Any]] = []
    if isinstance(outputs, Failed):
        return {"results": scores}
    glance = outputs.glance
    cbo = reference_outputs.cbo
    for row in ROWS:
        ours: Windows = getattr(glance, row)
        theirs: GlanceRow = getattr(cbo, row)
        for period, words in PERIODS.items():
            agent_amount: float = getattr(ours, period)
            cbo_amount: float | None = getattr(theirs, period)
            if cbo_amount is None:
                continue
            comment = f"In millions of dollars over {words}."
            cbo_score = {"key": f"{row}_cbo", "score": cbo_amount, "comment": comment}
            agent_score = {"key": f"{row}_agent", "score": agent_amount, "comment": comment}
            error_comment = f"""\
The agent's {agent_amount:,.1f} less CBO's {cbo_amount:,.1f}, in millions of \
dollars over {words}."""
            error = {
                "key": f"{row}_error",
                "score": agent_amount - cbo_amount,
                "comment": error_comment,
            }
            scores.extend([agent_score, cbo_score, error])
            break
    return {"results": scores}
