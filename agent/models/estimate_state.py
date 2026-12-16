from dataclasses import dataclass

from agent.models.at_a_glance_table import AtAGlanceTable
from agent.models.effects import Effects
from agent.models.legislation import Legislation
from agent.models.research import Research


@dataclass
class EstimateState:
    """What a run of the graph holds: the bill, its version, its text and each step's answer.

    A run starts with the bill, its version and its text. A step's answer is None
    until its subagent has given it.
    """

    # The bill to estimate, its number and title: 'H.R. 1, Sample Act'.
    bill: str
    # The version of it to estimate: 'As passed by the House on July 15, 2026'.
    version: str
    # The text of the bill, in that version.
    bill_text: str
    # The reader's answer.
    legislation: Legislation | None = None
    # The researcher's.
    research: Research | None = None
    # The analyst's.
    effects: Effects | None = None
    # The writer's: the table.
    glance: AtAGlanceTable | None = None
