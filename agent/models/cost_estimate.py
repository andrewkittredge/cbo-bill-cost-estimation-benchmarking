from dataclasses import dataclass

from agent.models.line_item import LineItem
from agent.models.outline import Outline


@dataclass
class CostEstimate:
    """A cost estimate of a bill, in the form the Congressional Budget Office uses."""

    # The bill, what it does, the assumptions and the components.
    outline: Outline
    # The figures: at most one per component, named after it. A component
    # with none was not estimated.
    line_items: list[LineItem]
