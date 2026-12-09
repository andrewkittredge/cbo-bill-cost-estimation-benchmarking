import logging
from typing import Any

from langsmith import get_current_run_tree
from pydantic import TypeAdapter

from agent.estimate.at_a_glance import at_a_glance
from agent.estimate.estimate_markdown import estimate_markdown
from agent.fetch.fetch_page import FetchPage
from agent.fetch.fetch_tool import fetch_tool
from agent.prepare_estimate import prepare_estimate
from evals.cbo.run_model.answer import Answer
from evals.cbo.run_model.blocked import BLOCKED

log = logging.getLogger(__name__)

# Writes an answer as the dict LangSmith records.
ANSWER_ADAPTER = TypeAdapter(Answer)


def run_model(inputs: dict[str, Any], metadata: dict[str, Any]) -> dict[str, Any]:
    """Prepare a cost estimate for one case's bill: the eval's target.

    One run of the agent (`prepare_estimate`): its modeler subagent outlines
    the estimate, a researcher subagent per component works out the figures,
    then the At a Glance figures are added up here. CBO's pages are blocked
    for every subagent (see blocked.py), and the subagents fetch with the
    eval's own tool, which withholds any other page that reports CBO's
    estimate of the bill (see `FetchPage`).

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
            records the run as failed, and the evaluators give it no scores.
        anthropic.APIError: If an API call fails.
        ValidationError: If a subagent's answer is not in its form.
    """
    case_id = metadata["case"]
    run = get_current_run_tree()
    if run is not None:
        run.name = case_id
    log.info("%s: started", case_id)
    question = inputs["question"]
    fetch = FetchPage(question, BLOCKED)
    tool = fetch_tool(fetch)
    prepared = prepare_estimate(question, blocked_domains=BLOCKED, fetch_tool=tool)
    glance = at_a_glance(prepared.estimate)
    markdown = estimate_markdown(prepared.estimate, glance)
    answer = Answer(
        reply=prepared.reply,
        estimate=prepared.estimate,
        glance=glance,
        markdown=markdown,
        pages=fetch.pages,
    )
    log.info("%s: ended: %s", case_id, prepared.reply)
    return ANSWER_ADAPTER.dump_python(answer)
