from pathlib import Path
from typing import Any

from langchain_core.messages import HumanMessage
from pydantic import validate_call

from agent.agent import plain_agent
from evals.cbo.dataset.reference import Reference
from evals.cbo.judges.compare_models.comparison import Comparison
from evals.cbo.judges.compare_models.comparison_markdown import comparison_markdown
from evals.cbo.judges.compare_models.fetch_tool import FETCH_TOOL
from evals.cbo.judges.compare_models.glance_scores import glance_scores
from evals.cbo.run_model.answer import Answer
from evals.cbo.run_model.failed import Failed

# The system prompt.
INSTRUCTIONS_PATH = Path(__file__).with_name("instructions.md")
INSTRUCTIONS = INSTRUCTIONS_PATH.read_text(encoding="utf-8")

# The message that gives Claude the request and where CBO's estimate is.
PROMPT_PATH = Path(__file__).with_name("prompt.md")
PROMPT_TEMPLATE = PROMPT_PATH.read_text(encoding="utf-8")

# What the evaluator returns when there is nothing to compare.
NO_SCORES: dict[str, Any] = {"results": []}

# The key of the feedback whose comment is the two boxes side by side.
KEY = "at_a_glance"

# How many API requests Claude may make, not counting resumed ones.
REQUESTS = 4


@validate_call
def compare_models(
    inputs: dict[str, Any], outputs: Answer | Failed, reference_outputs: Reference
) -> dict[str, Any]:
    """Set CBO's At a Glance figures beside the agent's: the eval's evaluator.

    Claude fetches CBO's cost estimate from cbo.gov (which is blocked for
    the agent, not here) and copies its At a Glance box; it is not shown
    the agent's table. The feedback `at_a_glance` has no score: its
    comment is the two boxes side by side, as markdown (see
    `comparison_markdown`). Then three scores per row of the box: CBO's
    amount, the agent's, and the agent's less CBO's (see `glance_scores`). When Claude could not read the
    estimate, there are no scores, and the comment says why.

    LangSmith passes dicts: pydantic (`validate_call`) builds the arguments
    from them.

    Args:
        inputs: The example's inputs: the question.
        outputs: What `run_model` returned, or `Failed` when it failed.
        reference_outputs: The page of CBO's estimate.

    Returns:
        The scores, as LangSmith's {"results": [...]}: none when the run
        failed.

    Raises:
        ValidationError: If the outputs are neither an `Answer` nor a
            `Failed`, or the reference outputs are not a `Reference`.
        Exception: If the Claude call fails or ends without a comparison.
            LangSmith records it as the evaluator's error on the run.
    """
    if isinstance(outputs, Failed):
        return NO_SCORES
    prompt = PROMPT_TEMPLATE.format(question=inputs["question"], cbo_url=reference_outputs.cbo_url)
    comparer = plain_agent(INSTRUCTIONS, [FETCH_TOOL], Comparison, REQUESTS)
    message = HumanMessage(prompt)
    ended = comparer.invoke({"messages": [message]})
    comparison: Comparison = ended["structured_response"]
    if not comparison.read_estimate:
        unread = {"key": KEY, "comment": comparison.comment}
        return {"results": [unread]}
    markdown = comparison_markdown(comparison, outputs.glance)
    boxes = {"key": KEY, "comment": markdown}
    scores = glance_scores(outputs.glance, comparison)
    return {"results": [boxes, *scores]}
