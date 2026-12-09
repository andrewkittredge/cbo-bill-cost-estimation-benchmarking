from dataclasses import dataclass
from typing import Any

from agent.models.node import Node


@dataclass
class Answer:
    """What `run_model` answers a case's question with: a run's outputs."""

    # The modeler's classification of the question: 'formula' or 'other'.
    question_type: str
    # The agent's reply.
    reply: str
    # The model's formulas, as text. Empty when the question got no formula.
    formula: str
    # The root's value. None if a variable is missing one, or there is no
    # formula.
    value: float | None
    # The root's unit, as the model has it.
    unit: str
    # The root's value in millions of dollars, the unit CBO's figure is in
    # (see `in_millions`). None when there is no value.
    millions: float | None
    # The model's nodes.
    nodes: dict[str, Node]
    # Every web page the agent's subagents retrieved: url, title, and kind
    # ('search result' or 'fetched'; 'blocked' or 'withheld' for one a
    # subagent asked to fetch and was refused, see `FetchPage`).
    pages: list[dict[str, Any]]
