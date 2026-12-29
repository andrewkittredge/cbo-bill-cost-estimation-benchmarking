from pydantic.dataclasses import dataclass


@dataclass
class Metadata:
    """An example's metadata: what names its case, CBO's headline figure and where it comes from.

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

    CBO_estimate: float
    """CBO's headline figure in millions of dollars, as in the example's
    outputs: LangSmith's table has no column for a key of those."""

    specified_authorization: bool
    """Whether that figure is the spending of amounts the bill, or the law
    whose authorization it extends, names in dollars (`headline_source_of`):
    predicting it is adding them up, not estimating, so the experiment
    leaves the case out."""
