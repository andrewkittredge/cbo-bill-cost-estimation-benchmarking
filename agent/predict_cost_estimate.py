import logging

from deepagents.backends.utils import create_file_data
from langchain_core.messages import HumanMessage
from langchain_core.tools import BaseTool
from langsmith import traceable  # pyright: ignore[reportUnknownVariableType]

from agent.build_deep_agent import build_deep_agent
from agent.models.reply import Reply

log = logging.getLogger(__name__)

# The file the bill's text is put in, among the files the agent and its
# subagents read with their file tools. The instructions.md of the reader,
# the researcher and the analyst name it.
BILL_PATH = "/bill.md"


@traceable
def predict_cost_estimate(question: str, bill_text: str, fetch_tool: BaseTool) -> Reply:
    """Have the agent predict the At a Glance table of CBO's cost estimate of a bill.

    One run of the deep agent: its four subagents, in turn, read the bill
    (the file BILL_PATH, which the run starts with), research its effects on
    the budget, work the amounts out and write the table.

    The call is one LangSmith trace when tracing is on (LANGSMITH_TRACING and
    LANGSMITH_API_KEY in the environment). With those unset nothing is traced.

    Args:
        question: What to estimate: the bill and its version.
        bill_text: The text of the bill, in that version.
        fetch_tool: The tool the subagents that read the bill and research
            it fetch web pages with (a `FetchPage` as a tool), their only
            way to the web: they have no search.

    Returns:
        The agent's reply and the table, both from the agent's answer (the
        run's `structured_response`): the table is the last subagent's, as the
        agent copied it.

    Raises:
        StructuredOutputValidationError: If an answer of the agent or the
            subagent is not in its form: Claude declined, or it was cut off.
        anthropic.APIError: If an API call fails.
    """
    log.info("predict_cost_estimate: started: %s", question)
    deep_agent = build_deep_agent(fetch_tool)
    message = HumanMessage(question)
    bill_file = create_file_data(bill_text)
    state = {"messages": [message], "files": {BILL_PATH: bill_file}}
    result = deep_agent.invoke(state)  # pyright: ignore[reportUnknownMemberType]
    response: Reply = result["structured_response"]
    log.info("predict_cost_estimate: %s: %s", response.glance.bill, response.reply)
    return response
