from dataclasses import dataclass


@dataclass
class Estimate:
    """One cost estimate in CBO's list of them: what the list says of it."""

    # The estimate's title: as a rule the bill's number and title.
    title: str
    # The bill's number, as 'H.R. 2102' or 'S. 410'. Empty for an estimate
    # that is not of one bill.
    bill_number: str
    # The version of the bill CBO scored, as 'As ordered reported by the
    # House Committee on Ways and Means on July 15, 2026'.
    description: str
    # The estimate's page on cbo.gov, and the day CBO published it.
    cbo_url: str
    published: str
