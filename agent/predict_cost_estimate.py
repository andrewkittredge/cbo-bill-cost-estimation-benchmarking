import logging

from langchain_core.messages import HumanMessage
from langchain_core.tools import BaseTool
from langsmith import traceable  # pyright: ignore[reportUnknownVariableType]

from agent.build_deep_agent import build_deep_agent
from agent.models.reply import Reply

log = logging.getLogger(__name__)


@traceable
def predict_cost_estimate(question: str, fetch_tool: BaseTool) -> Reply:
    """Have the agent predict the At a Glance table of CBO's cost estimate of a bill.

    One run of the deep agent: its `estimator` subagent reads the bill,
    researches its effects on the budget and answers with the table.

    The call is one LangSmith trace when tracing is on (LANGSMITH_TRACING and
    LANGSMITH_API_KEY in the environment). With those unset nothing is traced.

    Args:
        question: What to estimate: the bill and its version.
        fetch_tool: The tool the subagent fetches web pages with (a
            `FetchPage` as a tool), its only way to the web: it has no search.

    Returns:
        The agent's reply and the table, both from the agent's answer (the
        run's `structured_response`): the table is the estimator's, as the
        agent copied it.

    Raises:
        StructuredOutputValidationError: If an answer of the agent or the
            subagent is not in its form: Claude declined, or it was cut off.
        anthropic.APIError: If an API call fails.
    """
    log.info("predict_cost_estimate: started: %s", question)
    deep_agent = build_deep_agent(fetch_tool)
    message = HumanMessage(question)
    result = deep_agent.invoke({"messages": [message]})  # pyright: ignore[reportUnknownMemberType]
    response: Reply = result["structured_response"]
    log.info("predict_cost_estimate: %s: %s", response.glance.bill, response.reply)
    return response
