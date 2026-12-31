import logging
from typing import Any

from langchain.agents.middleware import ToolErrorMiddleware
from langgraph.constants import TAG_NOSTREAM
from langsmith import (
    get_current_run_tree,
    tracing_context,  # pyright: ignore[reportUnknownVariableType]
)
from pydantic import TypeAdapter

from agent.predict_cost_estimate import predict_cost_estimate
from evaluate.run_model.answer import Answer
from evaluate.run_model.blocked import BLOCKED
from leak_detection.leak_guard import LeakGuard
from leak_detection.refuse_blocked_sites import refuse_blocked_sites
from leak_detection.withhold_leaks import withhold_leaks
from llm.credentials.shared_client_chat_anthropic import SharedClientChatAnthropic
from web_fetch.fetch_failure import fetch_failure
from web_fetch.fetch_page import fetch_page

log = logging.getLogger(__name__)

JUDGE_MODEL = "claude-haiku-5-5"
"""The model that reads every page fetched: the small one, since there is one
call per page and the question put to it is simple."""

SEARCH_TYPE = "web_search_20260318"
"""The version of the API's web search the researcher's searcher is given."""

MAX_SEARCHES = 4
"""The most searches one searcher may make: every result stays in its context
and is sent again with each of its later requests."""

TELL_FETCH_FAILURES = ToolErrorMiddleware(fetch_failure, tools=[fetch_page])
"""Answers a fetch that raised with why it failed (`fetch_failure`), where the
run would otherwise end. LangSmith still records the call of the tool as
failed."""

FETCH_MIDDLEWARE = [withhold_leaks, refuse_blocked_sites, TELL_FETCH_FAILURES]
"""What is done around each fetch of a subagent's, the first outermost: the
judge reads a page only once it is known not to be of a blocked site, and
neither of the two sees a fetch raise."""

ANSWER_ADAPTER = TypeAdapter(Answer)
"""Writes an answer as the dict LangSmith records."""


def run_model(
    model_name: str,
    searcher_model_name: str,
    trace: bool,
    inputs: dict[str, Any],
    metadata: dict[str, Any],
) -> dict[str, Any]:
    """Predict the At a Glance table for one case's bill: the eval's target.

    One run of the agent (`predict_cost_estimate`) on the model named: its subagents read
    the bill, whose text the example holds, and work out the table. They read the web with the `fetch_page`
    tool, and the searcher, which the researcher hands its searches to, searches it with the API's web search. CBO's
    pages are blocked for both (see blocked.py, and `refuse_blocked_sites` for the fetches),
    and any other page fetched that Claude Haiku (the judge made here) finds to
    report CBO's estimate of the bill is withheld (see `withhold_leaks`). No judge
    reads what a search returns. A fetch that fails does not end the run: Claude
    is told why (`TELL_FETCH_FAILURES`).

    The run's trace in LangSmith is named after the case, not this function.
    The name is sent when the run ends, so a run still in progress shows as
    `run_model`. With `trace` false the trace is this run alone, its inputs and
    its answer: nothing the agent does under it (its subagents' requests, their
    fetches, the judge's calls) is sent to LangSmith.

    Args:
        model_name: The id of the Claude model the agent's subagents use.
        searcher_model_name: The id of the Claude model the searcher uses.
        trace: Whether the agent's steps are sent to LangSmith, under this run.
        inputs: The example's inputs: the bill, its version and its text.
        metadata: The example's metadata, of which `case` is the case's id.

    Returns:
        The `Answer`, as the dict LangSmith records as the run's outputs.

    Raises:
        ModelRefusalError: If Claude declines to answer a subagent. LangSmith
            records the run as failed, and the evaluator's feedback has no score.
        StructuredOutputValidationError: If a subagent's answer is not in
            its form: it was cut off, say.
        anthropic.APIError: If an API call fails.
    """
    case_id = metadata["case"]
    run = get_current_run_tree()
    if run is not None:
        run.name = case_id
    log.info("%s: started", case_id)
    bill = inputs["bill"]
    version = inputs["version"]
    bill_text = inputs["bill_text"]
    # The judge's replies are kept out of the agent's stream (the tag), which
    # would otherwise take them for the replies of the subagent that fetched.
    judge = SharedClientChatAnthropic(
        model_name=JUDGE_MODEL,
        # These three are named as pyright knows them, by the fields' aliases.
        max_tokens_to_sample=1000,
        timeout=None,
        stop=None,
        tags=[TAG_NOSTREAM],
    )
    guard = LeakGuard(bill, BLOCKED, judge)
    search: dict[str, Any] = {
        "type": SEARCH_TYPE,
        "name": "web_search",
        "max_uses": MAX_SEARCHES,
        "blocked_domains": BLOCKED,
    }
    with tracing_context(enabled=trace):
        glance = predict_cost_estimate(
            bill,
            version,
            bill_text,
            model_name,
            searcher_model_name,
            fetch_page,
            search,
            FETCH_MIDDLEWARE,
            guard,
        )
    markdown = glance.markdown()
    answer = Answer(markdown=markdown, glance=glance, pages=guard.pages)
    log.info("%s: ended", case_id)
    return ANSWER_ADAPTER.dump_python(answer)
