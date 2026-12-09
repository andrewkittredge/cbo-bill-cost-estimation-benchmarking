from pathlib import Path
from typing import Any

from langchain_core.messages import HumanMessage
from pydantic import TypeAdapter, validate_call

from agent.agent import plain_agent
from agent.models.node import Node
from evals.cbo.dataset.reference import Reference
from evals.cbo.judge_method.verdict import Verdict
from evals.cbo.run_model.answer import Answer
from evals.cbo.run_model.failed import Failed

# The judge's system prompt.
INSTRUCTIONS_PATH = Path(__file__).with_name("instructions.md")
INSTRUCTIONS = INSTRUCTIONS_PATH.read_text(encoding="utf-8")

# The message that gives the judge one model and where CBO's estimate is.
PROMPT_PATH = Path(__file__).with_name("prompt.md")
PROMPT_TEMPLATE = PROMPT_PATH.read_text(encoding="utf-8")

# Writes a model's nodes as the JSON the judge reads.
NODES_ADAPTER = TypeAdapter(dict[str, Node])

# What the evaluator returns when there is nothing to judge.
NO_SCORES: dict[str, Any] = {"results": []}

# The judge's one tool: it may fetch from CBO's site only, the estimate's
# page and the PDF it links to, with one fetch to spare.
FETCH_TOOL: dict[str, Any] = {
    "type": "web_fetch_20260209",
    "name": "web_fetch",
    "max_uses": 3,
    "allowed_domains": ["cbo.gov"],
}

# How many API requests the judge may make, not counting resumed ones.
REQUESTS = 4


@validate_call
def judge_method(
    inputs: dict[str, Any], outputs: Answer | Failed, reference_outputs: Reference
) -> dict[str, Any]:
    """Have Claude compare a model's method with CBO's estimate: an evaluator of the eval.

    `score_model` compares the two figures. This compares how they were
    reached: Claude fetches CBO's cost estimate from cbo.gov (which is
    blocked for the model builder, not for the judge), reads the model
    beside it and marks it, as the score `method_match`, from 1 (a
    different method) to 5 (CBO's method), with a comment that says where
    the two part. When Claude could not read the estimate there is no
    mark, and the comment says why.

    LangSmith passes dicts: pydantic (`validate_call`) builds the arguments
    from them.

    Args:
        inputs: The example's inputs: the question.
        outputs: What `run_model` returned, or `Failed` when it failed.
        reference_outputs: CBO's figure and its estimate's page.

    Returns:
        The scores, as LangSmith's {"results": [...]}: none when the run
        failed or the model has no formula.

    Raises:
        ValidationError: If the outputs are neither an `Answer` nor a
            `Failed`, or the reference outputs are not a `Reference`.
        Exception: If the Claude call fails or ends without a verdict.
            LangSmith records it as the evaluator's error on the run.
    """
    if isinstance(outputs, Failed) or not outputs.formula:
        return NO_SCORES
    nodes_json = NODES_ADAPTER.dump_json(outputs.nodes, indent=2)
    nodes = nodes_json.decode()
    prompt = PROMPT_TEMPLATE.format(
        question=inputs["question"],
        formula=outputs.formula,
        nodes=nodes,
        cbo_url=reference_outputs.cbo_url,
    )
    judge = plain_agent(INSTRUCTIONS, [FETCH_TOOL], Verdict, REQUESTS)
    message = HumanMessage(prompt)
    ended = judge.invoke({"messages": [message]})
    verdict: Verdict = ended["structured_response"]
    if not verdict.read_estimate:
        unread = {"key": "method_match", "comment": verdict.comment}
        return {"results": [unread]}
    match = {"key": "method_match", "score": verdict.method_match, "comment": verdict.comment}
    return {"results": [match]}
