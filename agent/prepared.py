from dataclasses import dataclass

from agent.models.cost_estimate import CostEstimate


@dataclass
class Prepared:
    """What `prepare_estimate` answers with: the estimate, and what the agent said of it."""

    # What the agent said: one to three sentences.
    reply: str
    estimate: CostEstimate
