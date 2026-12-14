from collections.abc import Callable
from pathlib import Path
from typing import Any

from openevals.llm import create_llm_as_judge  # pyright: ignore[reportUnknownVariableType]
from pydantic import validate_call

from evals.cbo.dataset.reference.reference import Reference
from evals.cbo.judges.explain_deficit_difference.comparison_markdown import (
    comparison_markdown,
)
from evals.cbo.judges.explain_deficit_difference.deficit_error import deficit_error
from evals.cbo.judges.explain_deficit_difference.explanation import Explanation
from evals.cbo.run_model.answer import Answer
from evals.cbo.run_model.failed import Failed
from llm.chat_model import chat_model
from llm.model import MODEL

# The system prompt.
INSTRUCTIONS_PATH = Path(__file__).with_name("instructions.md")
INSTRUCTIONS = INSTRUCTIONS_PATH.read_text(encoding="utf-8")

# The message that holds the agent's table and CBO's estimate.
PROMPT_PATH = Path(__file__).with_name("prompt.md")
PROMPT_TEMPLATE = PROMPT_PATH.read_text(encoding="utf-8")

# The key of the feedback: its score is the difference, its comment the explanation.
KEY = "deficit_difference"

# How the judge's model is asked for its answer: the API's structured
# output, since the model thinks, and a model that thinks cannot be made to
# answer with a tool call, which is LangChain's default.
STRUCTURED_OUTPUT: dict[str, str] = {"method": "json_schema"}


@validate_call
def explain_deficit_difference(outputs: Answer | Failed, reference_outputs: Reference) -> dict[str, Any]:
    """Have Claude explain why the agent's deficit differs from CBO's: an evaluator of the eval.

    The deficit is the row 'Increase or Decrease (-) in the Deficit', over
    the longest period CBO gives.

    One Claude call, of `MODEL` whichever model the agent used, made by an openevals judge (`create_llm_as_judge`),
    which fetches nothing: Claude is sent the agent's table
    with the basis of its figures, the two tables side by side (see
    `comparison_markdown`) and the page of CBO's estimate, which is in the
    example's reference output. The feedback `deficit_difference` has the
    difference as its score (`deficit_error`: the gap between the agent's
    deficit and CBO's, never negative, as a percentage of CBO's, worked out
    here, not by Claude) and
    Claude's explanation (an `Explanation`) as its comment, as markdown.
    The judge gives no score of its own: it is asked for the explanation
    alone.

    LangSmith passes dicts: pydantic (`validate_call`) builds the arguments
    from them.

    Args:
        outputs: What `run_model` returned, or `Failed` when it failed.
        reference_outputs: CBO's estimate.

    Returns:
        The feedback, as LangSmith's {"results": [...]}: none when the run
        failed.

    Raises:
        ValidationError: If the outputs are neither an `Answer` nor a
            `Failed`, or the reference outputs are not a `Reference`.
        anthropic.APIError: If the Claude call fails.
        ValidationError: If Claude's answer is not an `Explanation`.
    """
    if isinstance(outputs, Failed):
        return {"results": []}
    comparison = comparison_markdown(reference_outputs.cbo, outputs.glance)
    model = chat_model(MODEL)
    judge: Callable[..., Any] = create_llm_as_judge(
        prompt=PROMPT_TEMPLATE,
        system=INSTRUCTIONS,
        feedback_key=KEY,
        judge=model,
        output_schema=Explanation,
        structured_output_kwargs=STRUCTURED_OUTPUT,
    )
    answer: Explanation = judge(
        prediction=outputs.markdown,
        comparison=comparison,
        cbo_url=reference_outputs.cbo_url,
        page=reference_outputs.page,
    )
    error = deficit_error(reference_outputs.cbo, outputs.glance)
    explanation = {"key": KEY, "score": error, "comment": answer.explanation}
    return {"results": [explanation]}
