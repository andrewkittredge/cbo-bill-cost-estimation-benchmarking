from dataclasses import dataclass

from agent.subagents.step_4_writer.prediction import Prediction
from leak_detection.page import Page


@dataclass
class Answer:
    """What `run_model` answers a case's request with: a run's outputs."""

    markdown: str
    """The prediction as markdown, the table with the basis of its figures:
    the same as `glance`, for reading in LangSmith."""

    glance: Prediction
    """The prediction: the bill, its version, the predicted At a Glance
    table and the basis of its figures."""

    pages: list[Page]
    """Every page the subagent asked to fetch: the ones they read, and the ones
    refused as 'blocked' or 'withheld' (see `LeakGuard`)."""
