from collections.abc import Callable
from pathlib import Path
from typing import Any

from openevals.llm import create_llm_as_judge  # pyright: ignore[reportUnknownVariableType]
from pydantic import validate_call

from agent.models.markdown.amount_text import amount_text
from build_dataset.example.expected import Expected
from evaluate.judges.agent_estimate_of import (
    agent_estimate_of,
)
from evaluate.judges.comparison_markdown import (
    comparison_markdown,
)
from evaluate.judges.dollars_text import dollars_text
from evaluate.judges.estimate_error import estimate_error
from evaluate.judges.explanation import Explanation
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

KEY = "estimate_difference"
"""The key of the feedback: its score is the difference, its comment the two
figures, the two tables side by side, then the explanation."""

STRUCTURED_OUTPUT: dict[str, str] = {"method": "json_schema"}
"""How the judge's model is asked for its answer: the API's structured output,
since the model thinks, and a model that thinks cannot be made to answer with a
tool call, which is LangChain's default."""


@validate_call
def explain_estimate_difference(outputs: Answer | Failed, reference_outputs: Expected) -> dict[str, Any]:
    """Have Claude explain why the agent's figure differs from CBO's headline figure: an evaluator of the eval.

    CBO's figure is the example's `CBO_estimate`: the change in the deficit
    over ten years or, where that is zero, the spending subject to
    appropriation over five. The agent's is its figure for the same row and
    column (`agent_estimate_of`).

    One Claude call, of `MODEL` whichever model the agent used, made by an openevals judge (`create_llm_as_judge`),
    which fetches nothing: Claude is sent the agent's table
    with the basis of its figures, the two tables side by side (see
    `comparison_markdown`), the two figures to explain and the page of CBO's estimate, which is in the
    example's reference output. The feedback `estimate_difference` has the
    difference as its score (`estimate_error`: the base-10 logarithm of
    the factor between the agent's figure and CBO's, never negative, worked out
    here, not by Claude) and, as its comment, as markdown, a header with the two figures, the two tables side by
    side, then Claude's explanation (an `Explanation`).
    The judge gives no score of its own: it is asked for the explanation
    alone.

    LangSmith passes dicts: pydantic (`validate_call`) builds the arguments
    from them.

    Args:
        outputs: What `run_model` returned, or `Failed` when it failed.
        reference_outputs: CBO's estimate, with its headline figure.

    Returns:
        The feedback, as LangSmith's {"results": [...]}: none when the run
        failed.

    Raises:
        ValidationError: If the outputs are neither an `Answer` nor a
            `Failed`, or the reference outputs are not an `Expected`.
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
    agent_estimate = agent_estimate_of(reference_outputs.cbo, outputs.glance)
    cbo_amount = amount_text(reference_outputs.CBO_estimate)
    agent_amount = amount_text(agent_estimate.millions)
    answer: Explanation = judge(
        prediction=outputs.markdown,
        comparison=comparison,
        row=agent_estimate.row,
        period=agent_estimate.period,
        cbo_amount=cbo_amount,
        agent_amount=agent_amount,
        cbo_url=reference_outputs.cbo_url,
        page=reference_outputs.page,
    )
    error = estimate_error(reference_outputs.CBO_estimate, agent_estimate.millions)
    cbo_dollars = dollars_text(reference_outputs.CBO_estimate)
    agent_dollars = dollars_text(agent_estimate.millions)
    header = f"## CBO Estimate: {cbo_dollars} | LLM Analyst Estimate: {agent_dollars}"
    comment = f"{header}\n\n{comparison}\n\n{answer.explanation}"
    difference = {"key": KEY, "score": error, "comment": comment}
    return {"results": [difference]}
