from pathlib import Path

from deepagents import SubAgent
from langchain.agents.structured_output import ProviderStrategy

from agent.models.at_a_glance_table import AtAGlanceTable

# The subagent's system prompt.
INSTRUCTIONS_PATH = Path(__file__).with_name("instructions.md")
INSTRUCTIONS = INSTRUCTIONS_PATH.read_text(encoding="utf-8")

DESCRIPTION = """\
Step four of a cost estimate: writes the At a Glance table from the effects \
step three worked out: direct spending, revenues and spending subject to \
appropriation, each over the first fiscal year, the first five and the \
first ten, with the basis of the figures. Give it the person's request, \
word for word, then the answers of understands_legislation and \
quantifies_effects, copied exactly: it sees nothing else of this \
conversation, and it cannot read the web.\
"""

# The subagent's name, which the agent calls it by (see the agent's
# instructions.md).
NAME = "communicates_results"


# The subagent of step four: it communicates the results. It has no way to
# the web, and its answer is an `AtAGlanceTable`.
WRITER_SUB_AGENT = SubAgent(
    name=NAME,
    description=DESCRIPTION,
    system_prompt=INSTRUCTIONS,
    tools=[],
    response_format=ProviderStrategy(AtAGlanceTable),
)
