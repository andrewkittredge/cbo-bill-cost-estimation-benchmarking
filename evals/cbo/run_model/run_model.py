import logging
from typing import Any

from langsmith import get_current_run_tree
from pydantic import TypeAdapter
from server.formula.evaluate_tree import evaluate_tree
from server.llm.model_question import model_question
from server.mcp_tools.result_of import result_of
from server.model.apply_modeled import apply_modeled
from server.model.formula_text import formula_text
from server.routes.checked_modeled import checked_modeled
from server.routes.state_in import StateIn

from agent.fetch.fetch_tool import fetch_tool
from agent.models.formula_model import FormulaModel
from agent.models.proposal import FORMULA
from evals.cbo.run_model.answer import Answer
from evals.cbo.run_model.blocked import BLOCKED
from evals.cbo.run_model.in_millions import in_millions

log = logging.getLogger(__name__)

# Reads the model the app's functions built, which they keep as dicts.
MODEL_ADAPTER = TypeAdapter(FormulaModel)

# Writes an answer as the dict LangSmith records.
ANSWER_ADAPTER = TypeAdapter(Answer)


def run_model(inputs: dict[str, Any], metadata: dict[str, Any]) -> dict[str, Any]:
    """Build and fill a model for one question: the eval's target.

    One run of the app's agent (`model_question`): its modeler subagent
    builds the model, a researcher subagent per variable fills it, then the
    model is evaluated here. CBO's pages are blocked for every subagent (see
    blocked.py), and the subagents fetch with the eval's own tool, which
    withholds any other page that reports CBO's estimate of the bill (see
    `FetchPage`). The tailoring questions stay unanswered.

    The run's trace in LangSmith is named after the case, not this function.
    The name is sent when the run ends, so a run still in progress shows as
    `run_model`.

    Args:
        inputs: The example's inputs: the question.
        metadata: The example's metadata, of which `case` is the case's id.

    Returns:
        The `Answer`, as the dict LangSmith records as the run's outputs.

    Raises:
        LLMError: If the agent's run fails (an API call fails, Claude
            declines or an answer is cut off). LangSmith records the run as
            failed, and `score_model` gives it no scores.
        FormulaError: If an answer holds a formula that can't be evaluated.
    """
    case_id = metadata["case"]
    run = get_current_run_tree()
    if run is not None:
        run.name = case_id
    log.info("%s: started", case_id)
    question = inputs["question"]
    fetch = fetch_tool(question, BLOCKED)
    events = model_question(question, blocked_domains=BLOCKED, fetch_tool=fetch)
    checked = checked_modeled(events)
    modeled = result_of(checked)
    proposal = modeled["proposal"]
    state = StateIn(
        question="", category="", dialogue=[], root="", context=[], nodes={}
    )
    answer = Answer(
        question_type=proposal["question_type"],
        reply=modeled["reply"],
        formula="",
        value=None,
        unit="",
        millions=None,
        nodes={},
        pages=modeled["pages"],
    )
    if proposal["question_type"] != FORMULA:
        log.info("%s: ended without a formula: %s", case_id, modeled["reply"])
        return ANSWER_ADAPTER.dump_python(answer)
    apply_modeled(state, modeled)
    evaluation = evaluate_tree(state.nodes)
    built = state.model_dump()
    model = MODEL_ADAPTER.validate_python(built)
    answer.formula = formula_text(state)
    answer.value = evaluation.values.get(model.root)
    answer.unit = model.nodes[model.root].unit
    answer.nodes = model.nodes
    if answer.value is not None:
        answer.millions = in_millions(answer.value, answer.unit)
    log.info("%s: ended: %s = %s %s", case_id, model.root, answer.value, answer.unit)
    return ANSWER_ADAPTER.dump_python(answer)
