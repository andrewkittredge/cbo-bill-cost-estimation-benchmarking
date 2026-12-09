from dataclasses import dataclass, field

from agent.models.rationale_source import RationaleSource


@dataclass
class Node:
    """One variable of a formula model.

    A node with an `expression` is computed from the variables it names;
    otherwise it holds a `value`. Every field is empty until it is filled in.
    """

    description: str = ""
    unit: str = ""
    # Arithmetic over other variables' names. Empty if the node holds a value.
    expression: str = ""
    # None while no value has been found.
    value: float | None = None
    source_url: str = ""
    source_title: str = ""
    note: str = ""
    confidence: str = ""
    # Why the expression has this form, as the agent that proposed it
    # explained, and the pages that back it. Empty for an expression written
    # by hand.
    rationale: str = ""
    rationale_sources: list[RationaleSource] = field(default_factory=list[RationaleSource])
