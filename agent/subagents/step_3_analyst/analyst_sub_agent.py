from pathlib import Path

from deepagents import SubAgent
from langchain.agents.structured_output import ProviderStrategy

from agent.models.effects import Effects

# The subagent's system prompt.
INSTRUCTIONS_PATH = Path(__file__).with_name("instructions.md")
INSTRUCTIONS = INSTRUCTIONS_PATH.read_text(encoding="utf-8")

DESCRIPTION = """\
Step three of a cost estimate: works out, from the provisions step one \
found and the research of step two, the effect of each provision on its \
row of At a Glance over the first fiscal year, the first five and the first \
ten, with how it was worked out. Give it the person's request, word for \
word, then the answers of understands_legislation and researches_effects, \
copied exactly: it sees nothing else of this conversation, and it cannot \
read the web.\
"""

# The subagent's name, which the agent calls it by (see the agent's
# instructions.md).
NAME = "quantifies_effects"


# The subagent of step three: it analyzes and quantifies the effects. It has no way to
# the web, and its answer is an `Effects`.
ANALYST_SUB_AGENT = SubAgent(
    name=NAME,
    description=DESCRIPTION,
    system_prompt=INSTRUCTIONS,
    tools=[],
    response_format=ProviderStrategy(Effects),
)
