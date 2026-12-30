from collections.abc import Callable
from pathlib import Path
from typing import Any

from openevals.llm import create_llm_as_judge  # pyright: ignore[reportUnknownVariableType]
from pydantic import validate_call

from agent.subagents.step_4_writer.amount_text import amount_text
from build_dataset.reference.reference import Reference
from evaluate.judges.comparison_markdown import (
    comparison_markdown,
)
from evaluate.judges.explanation import Explanation
from evaluate.judges.figure_feedback import figure_feedback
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

DIRECT_KEY = "direct_spending_difference"
"""The key of the feedback on direct spending: its score is the difference,
its comment the two amounts, the two tables side by side, then the
explanation."""

APPROPRIATED_KEY = "spending_subject_to_appropriation_difference"
"""The key of the feedback on spending subject to appropriation, in the same
way."""

STRUCTURED_OUTPUT: dict[str, str] = {"method": "json_schema"}
"""How the judge's model is asked for its answer: the API's structured output,
since the model thinks, and a model that thinks cannot be made to answer with a
tool call, which is LangChain's default."""


@validate_call
def explain_estimate_difference(outputs: Answer | Failed, reference_outputs: Reference) -> dict[str, Any]:
    """Have Claude explain why the agent's two scored figures differ from CBO's: an evaluator of the eval.

    The two figures are direct spending under the third column of CBO's
    table (ten years) and spending subject to appropriation under its second
    (five years: CBO seldom estimates that row over ten), each read from
    CBO's table and from the agent's in the same row and column.

    One Claude call, of `MODEL` whichever model the agent used, made by an openevals judge (`create_llm_as_judge`),
    which fetches nothing: Claude is sent the agent's table
    with the basis of its figures, the two tables side by side (see
    `comparison_markdown`), the two figures to explain and the page of CBO's estimate, which is in the
    example's reference output. It answers with an explanation of each (an
    `Explanation`). A figure's feedback (`figure_feedback`) has the
    difference as its score (`estimate_error`: the base-10 logarithm of
    the factor between the agent's amount and CBO's, never negative, worked out
    in code, not by Claude) and, as its comment, as markdown, a header with the two amounts, the two tables side by
    side, then Claude's explanation of it.
    The judge gives no score of its own: it is asked for the explanations
    alone.

    LangSmith passes dicts: pydantic (`validate_call`) builds the arguments
    from them. An example's outputs have keys a `Reference` does not (see
    `Expected`), which are not read.

    Args:
        outputs: What `run_model` returned, or `Failed` when it failed.
        reference_outputs: CBO's estimate.

    Returns:
        The feedback, as LangSmith's {"results": [...]}: one for each of
        the two figures that both CBO and the agent estimated, and none
        when the run failed.

    Raises:
        ValidationError: If the outputs are neither an `Answer` nor a
            `Failed`, or the reference outputs are not a `Reference`.
        anthropic.APIError: If the Claude call fails.
        ValidationError: If Claude's answer is not an `Explanation`.
    """
    if isinstance(outputs, Failed):
        return {"results": []}
    cbo = reference_outputs.cbo
    agent = outputs.glance.table
    comparison = comparison_markdown(cbo, agent)
    model = chat_model(MODEL)
    judge: Callable[..., Any] = create_llm_as_judge(
        prompt=PROMPT_TEMPLATE,
        system=INSTRUCTIONS,
        feedback_key=DIRECT_KEY,
        judge=model,
        output_schema=Explanation,
        structured_output_kwargs=STRUCTURED_OUTPUT,
    )
    direct_period = cbo.periods[2]
    appropriated_period = cbo.periods[1]
    cbo_direct = cbo.direct_spending.ten
    agent_direct = agent.direct_spending.ten
    cbo_appropriated = cbo.spending_subject_to_appropriation.five
    agent_appropriated = agent.spending_subject_to_appropriation.five
    cbo_direct_text = amount_text(cbo_direct)
    agent_direct_text = amount_text(agent_direct)
    cbo_appropriated_text = amount_text(cbo_appropriated)
    agent_appropriated_text = amount_text(agent_appropriated)
    answer: Explanation = judge(
        prediction=outputs.markdown,
        comparison=comparison,
        direct_period=direct_period,
        cbo_direct=cbo_direct_text,
        agent_direct=agent_direct_text,
        appropriated_period=appropriated_period,
        cbo_appropriated=cbo_appropriated_text,
        agent_appropriated=agent_appropriated_text,
        cbo_url=reference_outputs.cbo_url,
        page=reference_outputs.page,
    )
    direct_feedback = figure_feedback(
        DIRECT_KEY,
        f"Direct Spending (Outlays), {direct_period}",
        cbo_direct,
        agent_direct,
        comparison,
        answer.direct_spending,
    )
    appropriated_feedback = figure_feedback(
        APPROPRIATED_KEY,
        f"Spending Subject to Appropriation (Outlays), {appropriated_period}",
        cbo_appropriated,
        agent_appropriated,
        comparison,
        answer.spending_subject_to_appropriation,
    )
    return {"results": direct_feedback + appropriated_feedback}
