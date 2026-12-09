from pathlib import Path
from typing import Any

from langchain_core.messages import HumanMessage
from pydantic import TypeAdapter, validate_call

from agent.agent import plain_agent
from agent.models.node import Node
from evals.cbo.compare_models.comparison import Comparison
from evals.cbo.compare_models.comparison_markdown import comparison_markdown
from evals.cbo.dataset.reference import Reference
from evals.cbo.judge_method.judge_method import FETCH_TOOL
from evals.cbo.run_model.answer import Answer
from evals.cbo.run_model.failed import Failed
from server.formula.evaluate_tree import evaluate_tree

# The system prompt.
INSTRUCTIONS_PATH = Path(__file__).with_name("instructions.md")
INSTRUCTIONS = INSTRUCTIONS_PATH.read_text(encoding="utf-8")

# The message that gives Claude one model and where CBO's estimate is.
PROMPT_PATH = Path(__file__).with_name("prompt.md")
PROMPT_TEMPLATE = PROMPT_PATH.read_text(encoding="utf-8")

# Writes a model's nodes as the dicts `evaluate_tree` takes.
NODES_ADAPTER = TypeAdapter(dict[str, Node])

# What the evaluator returns when there is nothing to compare.
NO_SCORES: dict[str, Any] = {"results": []}

# The key of the evaluator's one score.
KEY = "lines_matched"

# How many API requests Claude may make, not counting resumed ones.
REQUESTS = 4


@validate_call
def compare_models(
    inputs: dict[str, Any], outputs: Answer | Failed, reference_outputs: Reference
) -> dict[str, Any]:
    """Set CBO's model beside the agent's, line by line: an evaluator of the eval.

    Claude fetches CBO's cost estimate from cbo.gov (which is blocked for the
    model builder, not here), writes it as a model of the same kind as the
    agent's (formulas over named quantities, each with CBO's figure) and
    matches each of its quantities to the agent's variable that stands for
    the same thing. The score `lines_matched` is the share of CBO's
    quantities the agent's model has. Its comment is the comparison as
    markdown: both models' formulas, then a table with one row per quantity,
    CBO's variable and value beside the agent's (see `comparison_markdown`).
    When Claude could not read the estimate, there is no score, and the
    comment says why.

    LangSmith passes dicts: pydantic (`validate_call`) builds the arguments
    from them.

    Args:
        inputs: The example's inputs: the question.
        outputs: What `run_model` returned, or `Failed` when it failed.
        reference_outputs: CBO's figure and its estimate's page.

    Returns:
        The score, as LangSmith's {"results": [...]}: none when the run
        failed or the model has no formula.

    Raises:
        ValidationError: If the outputs are neither an `Answer` nor a
            `Failed`, or the reference outputs are not a `Reference`.
        Exception: If the Claude call fails or ends without a comparison.
            LangSmith records it as the evaluator's error on the run.
    """
    if isinstance(outputs, Failed) or not outputs.formula:
        return NO_SCORES
    node_dicts = NODES_ADAPTER.dump_python(outputs.nodes)
    evaluation = evaluate_tree(node_dicts)
    listed: list[str] = []
    for name, node in outputs.nodes.items():
        value = evaluation.values.get(name)
        listed.append(f"- {name}: {value} {node.unit}. {node.description} {node.note}")
    variables = "\n".join(listed)
    prompt = PROMPT_TEMPLATE.format(
        question=inputs["question"],
        formula=outputs.formula,
        variables=variables,
        cbo_url=reference_outputs.cbo_url,
    )
    comparer = plain_agent(INSTRUCTIONS, [FETCH_TOOL], Comparison, REQUESTS)
    message = HumanMessage(prompt)
    ended = comparer.invoke({"messages": [message]})
    comparison: Comparison = ended["structured_response"]
    cbo_lines = [line for line in comparison.lines if line.cbo_name]
    if not comparison.read_estimate or not cbo_lines:
        unread = {"key": KEY, "comment": comparison.comment}
        return {"results": [unread]}
    matched = [line for line in cbo_lines if line.model_name in outputs.nodes]
    share = len(matched) / len(cbo_lines)
    markdown = comparison_markdown(comparison, outputs.formula, outputs.nodes, evaluation.values)
    score = {"key": KEY, "score": share, "comment": markdown}
    return {"results": [score]}
