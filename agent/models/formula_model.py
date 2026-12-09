from dataclasses import dataclass, field

from agent.models.context_item import ContextItem
from agent.models.node import Node
from agent.models.turn import Turn


@dataclass
class FormulaModel:
    """A formula model: a question, the formula that answers it and its variables.

    It has the fields of `Model` in `frontend/src/model/model.ts`, which the
    app saves as JSON. A new one has nothing in it yet.
    """

    # The question the formula answers.
    question: str = ""
    # The subject area the question is filed under. Empty for a formula
    # written by hand.
    category: str = ""
    # Everything said so far, oldest first.
    dialogue: list[Turn] = field(default_factory=list[Turn])
    # When the model last changed, as an ISO 8601 time. Empty for a model
    # saved before models carried the time.
    updated_at: str = ""
    # The name of the variable that answers the question. Empty while there
    # is no formula.
    root: str = ""
    context: list[ContextItem] = field(default_factory=list[ContextItem])
    # The variables, by name.
    nodes: dict[str, Node] = field(default_factory=dict[str, Node])
