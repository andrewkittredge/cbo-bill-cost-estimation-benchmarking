from collections.abc import Callable
from pathlib import Path
from typing import Any

from langsmith.evaluation import EvaluationResult
from openevals.llm import create_llm_as_judge  # pyright: ignore[reportUnknownVariableType]
from pydantic import validate_call

from build_dataset.reference.reference import Reference
from common.at_a_glance.amount_text import amount_text
from common.at_a_glance.total_cost import total_cost
from evaluate.judges.estimate.comparison_markdown import (
    comparison_markdown,
)
from evaluate.judges.estimate.dollars_text import dollars_text
from evaluate.judges.estimate.estimate_error import estimate_error
from evaluate.judges.estimate.explanation import Explanation
from evaluate.run_model.answer import Answer
from evaluate.run_model.failed import Failed
from llm.chat_model import chat_model
from llm.model import MODEL

INSTRUCTIONS_PATH = Path(__file__).with_name("instructions.md")
"""The file of the system prompt."""

INSTRUCTIONS = INSTRUCTIONS_PATH.read_text(encoding="utf-8")
"""The system prompt."""

PROMPT_PATH = Path(__file__).with_name("prompt.md")
"""The file of the message that holds the agent's table and CBO's estimate."""

PROMPT_TEMPLATE = PROMPT_PATH.read_text(encoding="utf-8")
"""The message that holds the agent's table and CBO's estimate."""

KEY = "total_cost_difference"
"""The key of the feedback: its score is the difference, its comment the two
amounts, the two tables side by side, then the explanation. Where there is no
difference to work out it has no score, and its comment says why."""

RUN_FAILED = "No score: the run failed, so there is no table to set beside CBO's."
"""The comment of the feedback of a run that failed."""

NO_CBO_TOTAL = """\
No score: CBO's table has no total cost. It gives no amount for one of the \
three rows over five years, and for one over ten."""
"""The comment of the feedback where CBO's table cannot be added up."""

NO_AGENT_TOTAL = """\
No score: the agent's table has no total cost. It gives no amount for one of \
the three rows over the period CBO's total is read over."""
"""The comment of the feedback where the agent's table cannot be added up."""

STRUCTURED_OUTPUT: dict[str, str] = {"method": "json_schema"}
"""How the judge's model is asked for its answer: the API's structured output,
since the model thinks, and a model that thinks cannot be made to answer with a
tool call, which is LangChain's default."""


@validate_call
def explain_estimate_difference(
    outputs: Answer | Failed,
    reference_outputs: Reference,
) -> EvaluationResult:
    """Have Claude explain why the agent's total cost of the bill differs from CBO's: an evaluator of the eval.

    The total cost (`total_cost`) is direct spending less revenues, plus
    spending subject to appropriation, all three from one column: the
    longest period CBO estimates all three rows over, ten years, or five
    where CBO gives no amount for one of them over ten. CBO's table and the
    agent's are added up in the same way, the agent's in the column CBO's
    is.

    One Claude call, of `MODEL` whichever model the agent used, made by an openevals judge (`create_llm_as_judge`),
    which fetches nothing: Claude is sent the agent's table
    with the basis of its figures, the two tables side by side (see
    `comparison_markdown`), the two totals and the page of CBO's estimate, which is in the
    example's reference output. It answers with an explanation (an
    `Explanation`). The feedback has the
    difference as its score (`estimate_error`: the base-10 logarithm of
    the factor between the agent's total and CBO's, never negative, worked out
    in code, not by Claude) and, as its comment, as markdown, a header with the two totals, the two tables side by
    side, then Claude's explanation.
    The judge gives no score of its own: it is asked for the explanation
    alone.

    LangSmith passes dicts: pydantic (`validate_call`) builds the arguments
    from them. An example's outputs have keys a `Reference` does not (see
    `Expected`), which are not read.

    Args:
        outputs: What `run_model` returned, or `Failed` when it failed.
        reference_outputs: CBO's estimate.

    Returns:
        The feedback. It has no score, and a comment that says why, when
        the run failed or a total is missing (CBO estimates the three rows
        together over neither period, or the agent gave no amount for one),
        since there is no factor between an amount and none. Claude is not
        called then.

    Raises:
        ValidationError: If the outputs are neither an `Answer` nor a
            `Failed`, or the reference outputs are not a `Reference`.
        anthropic.APIError: If the Claude call fails.
        ValidationError: If Claude's answer is not an `Explanation`.
    """
    if isinstance(outputs, Failed):
        return EvaluationResult(key=KEY, comment=RUN_FAILED)
    cbo = reference_outputs.cbo
    agent = outputs.glance.table
    cbo_total = total_cost(cbo, cbo)
    agent_total = total_cost(agent, cbo)
    if cbo_total is None:
        return EvaluationResult(key=KEY, comment=NO_CBO_TOTAL)
    if agent_total is None:
        return EvaluationResult(key=KEY, comment=NO_AGENT_TOTAL)
    comparison = comparison_markdown(cbo, agent)
    model = chat_model(MODEL)
    judge: Callable[..., Any] = create_llm_as_judge(
        prompt=PROMPT_TEMPLATE,
        system=INSTRUCTIONS,
        feedback_key=KEY,
        judge=model,
        output_schema=Explanation,
        structured_output_kwargs=STRUCTURED_OUTPUT,
    )
    cbo_text = amount_text(cbo_total)
    agent_text = amount_text(agent_total)
    answer: Explanation = judge(
        prediction=outputs.markdown,
        comparison=comparison,
        cbo_total=cbo_text,
        agent_total=agent_text,
        cbo_url=reference_outputs.cbo_url,
        page=reference_outputs.page,
    )
    error = estimate_error(cbo_total, agent_total)
    cbo_dollars = dollars_text(cbo_total)
    agent_dollars = dollars_text(agent_total)
    header = f"## Total Cost: CBO Estimate: {cbo_dollars} | LLM Analyst Estimate: {agent_dollars}"
    comment = f"{header}\n\n{comparison}\n\n{answer.explanation}"
    return EvaluationResult(key=KEY, score=error, comment=comment)
