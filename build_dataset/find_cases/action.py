from dataclasses import dataclass


@dataclass
class Action:
    """One step a bill took in Congress, as govinfo.gov's record of the bill has it."""

    day: str
    """The day it happened, as '2026-07-22'."""

    text: str
    """What happened, as 'Ordered to be Reported (Amended) by Voice Vote.'"""
