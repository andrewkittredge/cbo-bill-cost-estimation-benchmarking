from dataclasses import dataclass

from agent.estimate.glance import Glance
from agent.fetch.page import Page
from agent.models.cost_estimate import CostEstimate


@dataclass
class Answer:
    """What `run_model` answers a case's request with: a run's outputs."""

    # The agent's reply.
    reply: str
    # The estimate: its outline and each component's line item.
    estimate: CostEstimate
    # The figures of its At a Glance box, worked out from the line items.
    glance: Glance
    # The estimate laid out as CBO's are (see `estimate_markdown`).
    markdown: str
    # Every page the subagents asked to fetch: the ones they read, and the
    # ones refused as 'blocked' or 'withheld' (see `FetchPage`). Their
    # searches are in the run's trace, not here.
    pages: list[Page]
