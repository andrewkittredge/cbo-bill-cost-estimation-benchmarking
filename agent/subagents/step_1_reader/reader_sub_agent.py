from pathlib import Path

from deepagents import SubAgent
from langchain.agents.structured_output import ProviderStrategy
from langchain_core.tools import BaseTool

from agent.models.legislation import Legislation

# The subagent's system prompt.
INSTRUCTIONS_PATH = Path(__file__).with_name("instructions.md")
INSTRUCTIONS = INSTRUCTIONS_PATH.read_text(encoding="utf-8")

DESCRIPTION = """\
Step one of a cost estimate: reads the text of the bill (the file /bill.md) and answers with \
the bill, its version, the first fiscal year of the estimate and its \
provisions, each with what it changes from current law and the row of At a \
Glance it would change, if any. Give it the person's request, word for \
word: it sees nothing else of this conversation.\
"""

# The subagent's name, which the agent calls it by (see the agent's
# instructions.md).
NAME = "understands_legislation"


def reader_sub_agent(fetch_tool: BaseTool) -> SubAgent:
    """The subagent of step one: it understands the legislative language.

    Args:
        fetch_tool: The tool it fetches web pages with (a `FetchPage` as a tool),
            its only way to the web: it has no search. The bill's text it
            reads from the run's files, not the web.

    Returns:
        The subagent, named NAME, for `create_deep_agent`. Its answer is
        a `Legislation`.
    """
    return SubAgent(
        name=NAME,
        description=DESCRIPTION,
        system_prompt=INSTRUCTIONS,
        tools=[fetch_tool],
        response_format=ProviderStrategy(Legislation),
    )
