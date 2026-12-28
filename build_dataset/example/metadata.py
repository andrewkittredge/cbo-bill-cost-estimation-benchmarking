from pydantic.dataclasses import dataclass


@dataclass
class Metadata:
    """An example's metadata: what names its case."""

    case: str
    """The case's id (the `Estimate`'s `case_id`)."""

    bill: str
    """The bill's number and title."""

    published: str
    """The day CBO published the estimate."""
