import logging
from typing import Any

from langchain_core.tools import BaseTool
from langsmith import traceable  # pyright: ignore[reportUnknownVariableType]

from agent.build_graph import build_graph
from agent.models.at_a_glance_table import AtAGlanceTable
from agent.models.estimate_state import EstimateState

log = logging.getLogger(__name__)


@traceable
def predict_cost_estimate(
    bill: str,
    version: str,
    bill_text: str,
    model_name: str,
    searcher_model_name: str,
    fetch_tool: BaseTool,
    search_tool: dict[str, Any],
) -> AtAGlanceTable:
    """Predict the At a Glance table of CBO's cost estimate of a bill.

    One run of the graph: its four subagents, in turn, read the bill (each
    starts with its text in a file), research its effects on the budget,
    work the amounts out and write the table. The graph hands each the
    answers of the steps before it.

    The call is one LangSmith trace when tracing is on (LANGSMITH_TRACING and
    LANGSMITH_API_KEY in the environment). With those unset nothing is traced.

    Args:
        bill: The bill to estimate, its number and title: "H.R. 1, Sample Act".
        version: The version of it to estimate: "As passed by the House on
            July 15, 2026".
        bill_text: The text of the bill, in that version.
        model_name: The id of the Claude model the subagents use:
            "claude-opus-5-5", say.
        searcher_model_name: The id of the Claude model used by the searcher,
            which the subagent that researches the bill hands its web
            searches to, and by the page reader, which the searcher hands
            each page to: the same as model_name, or a cheaper one.
        fetch_tool: The tool the subagents that read the bill and research
            it, and the page reader, fetch web pages with (a `FetchPage` as
            a tool).
        search_tool: The tool the searcher, which the subagent that
            researches the bill hands its web searches to, searches the web
            with: the definition of the API's web search (its `type` and
            `name`, and any `blocked_domains`), which Anthropic's servers
            run.

    Returns:
        The table: the last subagent's answer, as it gave it.

    Raises:
        ModelRefusalError: If Claude declines to answer a subagent. The
            steps after it are not run.
        StructuredOutputValidationError: If a subagent's answer is not in
            its form: it was cut off, say. The steps after it are not run.
        anthropic.APIError: If an API call fails.
    """
    log.info("predict_cost_estimate: started: %s", bill)
    graph = build_graph(model_name, searcher_model_name, fetch_tool, search_tool)
    asked = EstimateState(bill=bill, version=version, bill_text=bill_text)
    result = graph.invoke(asked)  # pyright: ignore[reportUnknownMemberType]
    glance: AtAGlanceTable = result["glance"]
    log.info("predict_cost_estimate: ended: %s", glance.bill)
    return glance
