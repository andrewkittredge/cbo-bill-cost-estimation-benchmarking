from dataclasses import dataclass

from agent.fetch.page import Page
from agent.models.at_a_glance_table import AtAGlanceTable


@dataclass
class Answer:
    """What `run_model` answers a case's request with: a run's outputs."""

    # The table as markdown, with the basis of its figures: the same as
    # `glance`, for reading in LangSmith.
    markdown: str
    # The agent's reply.
    reply: str
    # The predicted At a Glance table, with the deficit's row worked out
    # from the others.
    glance: AtAGlanceTable
    # Every page the subagent asked to fetch: the ones they read, and the
    # ones refused as 'blocked' or 'withheld' (see `FetchPage`). Their
    # searches are in the run's trace, not here.
    pages: list[Page]
