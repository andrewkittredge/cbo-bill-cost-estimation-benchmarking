import logging
from collections.abc import Sequence

from langchain_core.messages import HumanMessage
from langchain_core.tools import BaseTool
from langsmith import traceable  # pyright: ignore[reportUnknownVariableType]

from agent.agent import build_deep_agent
from agent.llm_error import LLMError
from agent.models.glance import Glance
from agent.models.reply import Reply
from agent.prepared import Prepared
from agent.subagent_answers import subagent_answers
from agent.subagents.estimator import estimator

log = logging.getLogger(__name__)

# The name of the run that holds one whole call in LangSmith.
TRACE_NAME = "prepare_estimate"


@traceable(name=TRACE_NAME)
def prepare_estimate(
    question: str,
    blocked_domains: Sequence[str] = (),
    fetch_tool: BaseTool | None = None,
) -> Prepared:
    """Have the agent predict the At a Glance table of CBO's cost estimate of a bill.

    One run of the deep agent: its `estimator` subagent reads the bill,
    researches its effects on the budget and answers with the table.

    The call is one LangSmith trace when tracing is on (LANGSMITH_TRACING and
    LANGSMITH_API_KEY in the environment). With those unset nothing is traced.

    Args:
        question: What to estimate: the bill and its version.
        blocked_domains: Sites the subagent may neither search nor fetch
            (see `search_tools`). Empty: none.
        fetch_tool: A tool the subagent fetches pages with in place of the
            API's (see `search_tools`). None: the API's.

    Returns:
        The agent's reply and the table: the last the estimator answered
        with.

    Raises:
        LLMError: If Claude declines, an answer is cut off, or the agent
            ends without having had the bill estimated.
        anthropic.APIError: If an API call fails.
        ValidationError: If the subagent's answer is not in its form.
    """
    log.info("prepare_estimate: started: %s", question)
    preparing = build_deep_agent(blocked_domains, fetch_tool)
    message = HumanMessage(question)
    ended = preparing.invoke({"messages": [message]})
    answers = subagent_answers(ended["messages"], estimator.NAME)
    if not answers:
        raise LLMError("The agent did not have the bill estimated.")
    glance = Glance.model_validate(answers[-1])
    said: Reply = ended["structured_response"]
    log.info("prepare_estimate: %s: %s", glance.bill, said.reply)
    return Prepared(said.reply, glance)
