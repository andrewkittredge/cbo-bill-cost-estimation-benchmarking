from dataclasses import dataclass

from build_dataset.find_cases.action import Action
from build_dataset.find_cases.text_version import TextVersion


@dataclass
class BillStatus:
    """What govinfo.gov's record of a bill says of it: what happened to it and the texts published."""

    actions: list[Action]
    """The steps the bill took in Congress."""

    texts: list[TextVersion]
    """The printings of the bill's text that govinfo.gov publishes."""
