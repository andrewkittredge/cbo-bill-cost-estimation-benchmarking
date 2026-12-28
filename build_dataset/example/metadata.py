from pydantic.dataclasses import dataclass


@dataclass
class Metadata:
    """An example's metadata: what names its case, and CBO's headline figure.

    LangSmith's table of a dataset's examples has a column for each key.
    """

    case: str
    """The case's id (the `Estimate`'s `case_id`)."""

    bill: str
    """The bill's number and title."""

    published: str
    """The day CBO published the estimate."""

    CBO_estimate: float
    """CBO's headline figure in millions of dollars, as in the example's
    outputs: LangSmith's table has no column for a key of those."""
