import logging
from typing import Any

from langchain_core.tools import StructuredTool
from langsmith import get_current_run_tree
from pydantic import TypeAdapter

from agent.estimate.prepare_estimate import prepare_estimate
from agent.fetch.fetch_page import TOOL_ARGS, TOOL_DESCRIPTION, TOOL_NAME, FetchPage
from evals.cbo.run_model.answer import Answer
from evals.cbo.run_model.blocked import BLOCKED
from evals.cbo.run_model.glance_markdown import glance_markdown

log = logging.getLogger(__name__)

# Writes an answer as the dict LangSmith records.
ANSWER_ADAPTER = TypeAdapter(Answer)


def run_model(inputs: dict[str, Any], metadata: dict[str, Any]) -> dict[str, Any]:
    """Predict the At a Glance table for one case's bill: the eval's target.

    One run of the agent (`prepare_estimate`): its estimator subagent reads
    the bill and works out the table. Its only way to the web is the fetch tool made
    here: it has no search. CBO's pages are blocked for it (see blocked.py),
    and any other page that reports CBO's estimate of the bill is withheld
    (see `FetchPage`).

    The run's trace in LangSmith is named after the case, not this function.
    The name is sent when the run ends, so a run still in progress shows as
    `run_model`.

    Args:
        inputs: The example's inputs: the question.
        metadata: The example's metadata, of which `case` is the case's id.

    Returns:
        The `Answer`, as the dict LangSmith records as the run's outputs.

    Raises:
        LLMError: If Claude declines or an answer is cut off. LangSmith
            records the run as failed, and the evaluators give it no feedback.
        anthropic.APIError: If an API call fails.
        ValidationError: If the subagent's answer is not in its form.
    """
    case_id = metadata["case"]
    run = get_current_run_tree()
    if run is not None:
        run.name = case_id
    log.info("%s: started", case_id)
    question = inputs["question"]
    fetch = FetchPage(question, BLOCKED)
    tool = StructuredTool.from_function(
        func=fetch,
        name=TOOL_NAME,
        description=TOOL_DESCRIPTION,
        args_schema=TOOL_ARGS,
    )
    prepared = prepare_estimate(question, tool)
    markdown = glance_markdown(prepared.glance)
    answer = Answer(
        markdown=markdown,
        reply=prepared.reply,
        glance=prepared.glance,
        pages=fetch.pages,
    )
    log.info("%s: ended: %s", case_id, prepared.reply)
    return ANSWER_ADAPTER.dump_python(answer)
