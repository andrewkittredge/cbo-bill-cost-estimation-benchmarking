import logging
from collections.abc import Sequence

from langchain_core.messages import HumanMessage
from langchain_core.tools import BaseTool
from langsmith import traceable  # pyright: ignore[reportUnknownVariableType]

from agent.agent import build_deep_agent
from agent.llm_error import LLMError
from agent.models.cost_estimate import CostEstimate
from agent.models.line_item import LineItem
from agent.models.outline import Outline
from agent.models.reply import Reply
from agent.prepared import Prepared
from agent.subagent_answers import subagent_answers
from agent.subagents.modeler import modeler
from agent.subagents.researcher import researcher

log = logging.getLogger(__name__)

# The name of the run that holds one whole call in LangSmith.
TRACE_NAME = "prepare_estimate"


@traceable(name=TRACE_NAME)
def prepare_estimate(
    question: str,
    blocked_domains: Sequence[str] = (),
    fetch_tool: BaseTool | None = None,
) -> Prepared:
    """Have the agent prepare a cost estimate of a bill.

    One run of the deep agent: its `modeler` subagent outlines the estimate
    (the bill, the assumptions and the components that change the budget),
    then a `researcher` subagent per component works out that component's
    figures, all at the same time.

    The call is one LangSmith trace when tracing is on (LANGSMITH_TRACING and
    LANGSMITH_API_KEY in the environment). With those unset nothing is traced.

    Args:
        question: What to estimate: the bill and its version.
        blocked_domains: Sites the subagents may neither search nor fetch
            (see `search_tools`). Empty: none.
        fetch_tool: A tool the subagents fetch pages with in place of the
            API's (see `search_tools`). None: the API's.

    Returns:
        The agent's reply and the estimate: the last outline built, with the
        line item of each of its components that got one. A line item that
        names no component of the outline is left out, and so is all but
        the last for one component.

    Raises:
        LLMError: If Claude declines, an answer is cut off, or the agent
            ends without having had an estimate outlined.
        anthropic.APIError: If an API call fails.
        ValidationError: If a subagent's answer is not in its form.
    """
    log.info("prepare_estimate: started: %s", question)
    preparing = build_deep_agent(blocked_domains, fetch_tool)
    message = HumanMessage(question)
    ended = preparing.invoke({"messages": [message]})
    messages = ended["messages"]
    outlines = subagent_answers(messages, modeler.NAME)
    if not outlines:
        raise LLMError("The agent did not outline an estimate.")
    outline = Outline.model_validate(outlines[-1])
    names = {component.name for component in outline.components}
    by_name: dict[str, LineItem] = {}
    for fields in subagent_answers(messages, researcher.NAME):
        item = LineItem.model_validate(fields)
        if item.name in names:
            by_name[item.name] = item
    line_items = list(by_name.values())
    said: Reply = ended["structured_response"]
    estimated = ", ".join(by_name)
    log.info("prepare_estimate: %s: estimated %s: %s", outline.bill, estimated, said.reply)
    estimate = CostEstimate(outline=outline, line_items=line_items)
    return Prepared(said.reply, estimate)
