from dataclasses import dataclass

from agent.fetch.page import Page
from agent.models.cost_estimate import CostEstimate


@dataclass
class Answer:
    """What `run_model` answers a case's request with: a run's outputs."""

    # The estimate laid out as CBO lays out a cost estimate, as markdown:
    # the same figures as `estimate`, for reading in LangSmith.
    markdown: str
    # The agent's reply.
    reply: str
    # The estimate: its outline, each component's line item, and its At a
    # Glance figures, added up from the line items.
    estimate: CostEstimate
    # Every page the subagents asked to fetch: the ones they read, and the
    # ones refused as 'blocked' or 'withheld' (see `FetchPage`). Their
    # searches are in the run's trace, not here.
    pages: list[Page]
