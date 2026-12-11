from pathlib import Path

from deepagents import SubAgent
from langchain.agents.structured_output import ProviderStrategy
from langchain_core.tools import BaseTool

from agent.models.at_a_glance_table import AtAGlanceTable

# The subagent's system prompt.
INSTRUCTIONS_PATH = Path(__file__).with_name("instructions.md")
INSTRUCTIONS = INSTRUCTIONS_PATH.read_text(encoding="utf-8")

DESCRIPTION = """\
Predicts the At a Glance table of CBO's cost estimate of a bill, from the \
bill's text and data on the web: direct spending, revenues and spending \
subject to appropriation, each over the first fiscal year, the first five \
and the first ten, with the basis of the figures. Give it the person's \
request, word for word: it sees nothing else of this conversation.\
"""

# The subagent's name, which the agent calls it by (see the agent's
# instructions.md) and its answer is found by.
NAME = "estimates_bill"


def estimator_sub_agent(fetch_tool: BaseTool) -> SubAgent:
    """The subagent that predicts the At a Glance table.

    Args:
        fetch_tool: The tool it fetches web pages with (a `FetchPage` as a tool),
            its only way to the web: it has no search.

    Returns:
        The subagent, named NAME, for `create_deep_agent`. Its answer is
        an `AtAGlanceTable`.
    """
    return SubAgent(
        name=NAME,
        description=DESCRIPTION,
        system_prompt=INSTRUCTIONS,
        tools=[fetch_tool],
        response_format=ProviderStrategy(AtAGlanceTable),
    )
