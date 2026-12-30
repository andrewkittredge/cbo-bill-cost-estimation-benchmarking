from pydantic.dataclasses import dataclass


@dataclass
class Metadata:
    """An example's metadata: what names its case, CBO's figure the agent is scored on and whether it is left out.

    LangSmith's table of a dataset's examples has a column for each key, and
    its examples can be listed by one (the experiment lists them by
    `specified_authorization`).
    """

    case: str
    """The case's id (the `Estimate`'s `case_id`)."""

    bill: str
    """The bill's number and title."""

    published: str
    """The day CBO published the estimate."""

    CBO_total_cost: float
    """What CBO's table says the bill costs in all, in millions of dollars,
    as in the example's outputs: LangSmith's table has no column for a key
    of those."""

    specified_authorization: bool
    """Whether CBO's spending subject to appropriation is the spending of
    amounts the bill, or the law whose authorization it extends, names in
    dollars (`authorization_source_of`): predicting it is adding them up,
    not estimating, so the experiment leaves the case out."""
