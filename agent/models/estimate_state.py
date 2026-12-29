from dataclasses import dataclass

from agent.models.research import Research
from agent.subagents.step_1_reader.legislation import Legislation
from agent.subagents.step_3_analyst.effects import Effects
from agent.subagents.step_4_writer.prediction import Prediction


@dataclass
class EstimateState:
    """What a run of the graph holds: the bill, its version, its text and each step's answer.

    A run starts with the bill, its version and its text. A step's answer is None
    until its subagent has given it.
    """

    bill: str
    """The bill to estimate, its number and title: 'H.R. 1, Sample Act'."""

    version: str
    """The version of the bill to estimate: 'As passed by the House on July 15,
    2026'."""

    bill_text: str
    """The text of the bill, in that version."""

    legislation: Legislation | None = None
    """The reader's answer."""

    research: Research | None = None
    """The researcher's answer."""

    effects: Effects | None = None
    """The analyst's answer."""

    glance: Prediction | None = None
    """The writer's answer: the table, with the basis of its figures."""
