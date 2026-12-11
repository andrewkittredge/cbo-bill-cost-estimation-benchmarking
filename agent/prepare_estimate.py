import logging

from langchain_core.messages import HumanMessage
from langchain_core.tools import BaseTool
from langsmith import traceable  # pyright: ignore[reportUnknownVariableType]

from agent.build_deep_agent import build_deep_agent
from agent.estimate.prepared import Prepared
from agent.estimate.subagent_answers import subagent_answers
from agent.llm.llm_error import LLMError
from agent.models.at_a_glance_table import AtAGlanceTable
from agent.models.reply import Reply
from agent.subagents.estimator import estimator_sub_agent

log = logging.getLogger(__name__)

@traceable
def prepare_estimate(question: str, fetch_tool: BaseTool) -> Prepared:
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
        The agent's reply and the table: the last the estimator answered
        with.

    Raises:
        LLMError: If Claude declines, an answer is cut off, or the agent
            ends without having had the bill estimated.
        anthropic.APIError: If an API call fails.
        ValidationError: If the subagent's answer is not in its form.
    """
    log.info("prepare_estimate: started: %s", question)
    deep_agent = build_deep_agent(fetch_tool)
    message = HumanMessage(question)
    ended = deep_agent.invoke({"messages": [message]})  # pyright: ignore[reportUnknownMemberType]
    answers = subagent_answers(ended["messages"], estimator_sub_agent.NAME)
    if not answers:
        raise LLMError("The agent did not have the bill estimated.")
    glance = AtAGlanceTable.model_validate(answers[-1])
    said: Reply = ended["structured_response"]
    log.info("prepare_estimate: %s: %s", glance.bill, said.reply)
    return Prepared(said.reply, glance)
