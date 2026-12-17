from pathlib import Path
from typing import Any

from deepagents import SubAgent
from langchain.agents.structured_output import ProviderStrategy
from langchain_core.language_models import BaseChatModel
from langchain_core.tools import BaseTool

from agent.models.research import Research

# The subagent's system prompt.
INSTRUCTIONS_PATH = Path(__file__).with_name("instructions.md")
INSTRUCTIONS = INSTRUCTIONS_PATH.read_text(encoding="utf-8")

# The subagent's name: the researcher names it in a `task` call, and its runs
# have it in a trace.
NAME = "searcher"

# What the researcher's `task` tool says of it, so the researcher knows what
# to send it.
DESCRIPTION = """\
Searches the web for one thing the research needs and reads the pages it \
finds. Send it one question: the provision's section, what to find (a \
figure, a fact, where an agency publishes its data) and the years it is \
for. It answers with what it read, each finding with the URL of the page it \
read it on, and what it did not find."""


def searcher_sub_agent(
    model: BaseChatModel,
    fetch_tool: BaseTool,
    search_tool: dict[str, Any],
) -> SubAgent:
    """The subagent the researcher hands its web searches to.

    Args:
        model: The chat model it runs on.
        fetch_tool: The tool it reads the pages it finds with (a `FetchPage`
            as a tool).
        search_tool: The tool it searches the web with: the definition of
            the API's web search, which Anthropic's servers run.

    Returns:
        The subagent's spec, one of the researcher's `subagents`. A run of it
        starts on the question the researcher sends with its `task` tool,
        and its answer is a `Research`, which the researcher is sent as JSON.
    """
    form = ProviderStrategy(Research)
    subagent: SubAgent = {
        "name": NAME,
        "description": DESCRIPTION,
        "system_prompt": INSTRUCTIONS,
        "model": model,
        "tools": [fetch_tool, search_tool],
        "response_format": form,
    }
    return subagent
