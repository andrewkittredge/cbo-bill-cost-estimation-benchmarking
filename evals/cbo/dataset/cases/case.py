from dataclasses import dataclass


@dataclass
class Case:
    """One CBO cost estimate: the question it answers and CBO's figure."""

    # Names the case in LangSmith; its example's id is derived from it.
    id: str
    # The bill's number and title.
    bill: str
    # What the agent is asked: the At a Glance table of a cost estimate of
    # the bill, in the version CBO scored.
    question: str
    # Where the bill's text is published, on govinfo.gov: the version CBO
    # scored, or the nearest one published.
    bill_url: str
    # CBO's headline figure in millions of dollars: positive for a cost
    # (more spending or less revenue), negative for a saving. The eval does
    # not use it: the evaluator reads CBO's figures from the estimate itself.
    cbo_millions: float
    # The fiscal years that figure covers, as '2027-2036'.
    period: str
    # The estimate's page on cbo.gov, and the day CBO published it.
    cbo_url: str
    published: str
