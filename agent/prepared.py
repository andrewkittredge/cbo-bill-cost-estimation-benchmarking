from dataclasses import dataclass

from agent.models.glance import Glance


@dataclass
class Prepared:
    """What `prepare_estimate` answers with: the table, and what the agent said of it."""

    # What the agent said: one to three sentences.
    reply: str
    # The predicted At a Glance table.
    glance: Glance
