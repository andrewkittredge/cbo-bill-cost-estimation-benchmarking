from dataclasses import dataclass

from agent.subagents.step_4_writer.at_a_glance_table import AtAGlanceTable
from leak_detection.page import Page


@dataclass
class Answer:
    """What `run_model` answers a case's request with: a run's outputs."""

    markdown: str
    """The table as markdown, with the basis of its figures: the same as
    `glance`, for reading in LangSmith."""

    glance: AtAGlanceTable
    """The predicted At a Glance table, with the deficit's row worked out from
    the others."""

    pages: list[Page]
    """Every page the subagent asked to fetch: the ones they read, and the ones
    refused as 'blocked' or 'withheld' (see `LeakGuard`)."""
