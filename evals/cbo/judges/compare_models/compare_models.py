from pathlib import Path
from typing import Any

from langchain_core.messages import HumanMessage
from pydantic import validate_call

from agent.agent import plain_agent
from evals.cbo.dataset.reference import Reference
from evals.cbo.judges.compare_models.comparison import Comparison
from evals.cbo.judges.compare_models.comparison_markdown import comparison_markdown
from evals.cbo.judges.compare_models.glance_errors import glance_errors
from evals.cbo.judges.judge_method.judge_method import FETCH_TOOL
from evals.cbo.run_model.answer import Answer
from evals.cbo.run_model.failed import Failed

# The system prompt.
INSTRUCTIONS_PATH = Path(__file__).with_name("instructions.md")
INSTRUCTIONS = INSTRUCTIONS_PATH.read_text(encoding="utf-8")

# The message that gives Claude one estimate and where CBO's is.
PROMPT_PATH = Path(__file__).with_name("prompt.md")
PROMPT_TEMPLATE = PROMPT_PATH.read_text(encoding="utf-8")

# What the evaluator returns when there is nothing to compare.
NO_SCORES: dict[str, Any] = {"results": []}

# The key of the score that says how many of CBO's components the agent has.
KEY = "lines_matched"

# How many API requests Claude may make, not counting resumed ones.
REQUESTS = 4


@validate_call
def compare_models(
    inputs: dict[str, Any], outputs: Answer | Failed, reference_outputs: Reference
) -> dict[str, Any]:
    """Set CBO's estimate beside the agent's, figure by figure: an evaluator of the eval.

    Claude fetches CBO's cost estimate from cbo.gov (which is blocked for
    the agent, not here), copies its At a Glance figures and lists its
    components, each matched to the agent's component that stands for the
    same effect. The score `lines_matched` is the share of CBO's components
    the agent's estimate has; its comment is the comparison as markdown (see
    `comparison_markdown`). Then one score per row of At a Glance: the
    agent's amount less CBO's (see `glance_errors`). When Claude could not
    read the estimate, there are no scores, and the comment says why.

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
    prompt = PROMPT_TEMPLATE.format(
        question=inputs["question"],
        estimate=outputs.estimate.model_dump_json(indent=2),
        cbo_url=reference_outputs.cbo_url,
    )
    comparer = plain_agent(INSTRUCTIONS, [FETCH_TOOL], Comparison, REQUESTS)
    message = HumanMessage(prompt)
    ended = comparer.invoke({"messages": [message]})
    comparison: Comparison = ended["structured_response"]
    if not comparison.read_estimate:
        unread = {"key": KEY, "comment": comparison.comment}
        return {"results": [unread]}
    markdown = comparison_markdown(comparison, outputs.estimate)
    matched: dict[str, Any] = {"key": KEY, "comment": markdown}
    cbo_lines = [line for line in comparison.lines if line.cbo_title]
    if cbo_lines:
        names = {component.name for component in outputs.estimate.outline.components}
        found = [line for line in cbo_lines if line.component in names]
        matched["score"] = len(found) / len(cbo_lines)
    errors = glance_errors(outputs.estimate.at_a_glance, comparison)
    return {"results": [matched, *errors]}
