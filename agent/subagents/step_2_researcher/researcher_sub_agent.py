from pathlib import Path

from deepagents import SubAgent
from langchain.agents.structured_output import ProviderStrategy
from langchain_core.tools import BaseTool

from agent.models.research import Research

# The subagent's system prompt.
INSTRUCTIONS_PATH = Path(__file__).with_name("instructions.md")
INSTRUCTIONS = INSTRUCTIONS_PATH.read_text(encoding="utf-8")

DESCRIPTION = """\
Step two of a cost estimate: researches, on the web, the effects on the \
budget of the provisions step one found, and answers with the figures and \
facts found, each with its source, and what could not be found. Give it \
the person's request, word for word, then the answer of \
understands_legislation, copied exactly: it sees nothing else of this \
conversation.\
"""

# The subagent's name, which the agent calls it by (see the agent's
# instructions.md).
NAME = "researches_effects"


def researcher_sub_agent(fetch_tool: BaseTool) -> SubAgent:
    """The subagent of step two: it researches the potential effects.

    Args:
        fetch_tool: The tool it fetches web pages with (a `FetchPage` as a tool),
            its only way to the web: it has no search.

    Returns:
        The subagent, named NAME, for `create_deep_agent`. Its answer is
        a `Research`.
    """
    return SubAgent(
        name=NAME,
        description=DESCRIPTION,
        system_prompt=INSTRUCTIONS,
        tools=[fetch_tool],
        response_format=ProviderStrategy(Research),
    )
