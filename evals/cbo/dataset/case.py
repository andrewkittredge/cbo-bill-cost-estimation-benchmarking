from dataclasses import dataclass


@dataclass
class Case:
    """One CBO cost estimate: the question it answers and CBO's figure."""

    # Names the case in LangSmith; its example's id is derived from it.
    id: str
    # The bill's number and title.
    bill: str
    # What the model builder is asked. It names the bill, the version CBO
    # scored, the quantity, the period and the unit.
    question: str
    # CBO's headline figure in millions of dollars, the unit CBO reports in:
    # positive for a cost (more spending or less revenue), negative for a
    # saving.
    cbo_millions: float
    # The fiscal years the figure covers, as '2027-2036'.
    period: str
    # The estimate's page on cbo.gov, and the day CBO published it.
    cbo_url: str
    published: str
