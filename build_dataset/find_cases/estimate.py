import uuid
from dataclasses import dataclass

from slugify import slugify

NAMESPACE = uuid.UUID("b19a452e-7a95-47cc-82f5-00f6ca8f6989")
"""Example ids are derived from case ids under this namespace, so a case's
example can be found from its id (the experiment's `--case`)."""

ID_LENGTH = 50
"""The longest a case's id may be, in characters."""


@dataclass
class Estimate:
    """One cost estimate in CBO's list of them: what the list says of it."""

    title: str
    """The estimate's title: as a rule the bill's number and title."""

    bill_number: str
    """The bill's number, as 'H.R. 2102' or 'S. 410'. Empty for an estimate
    that is not of one bill."""

    description: str
    """The version of the bill CBO scored, as 'As ordered reported by the House
    Committee on Ways and Means on July 15, 2026'."""

    cbo_url: str
    """The estimate's page on cbo.gov."""

    published: str
    """The day CBO published the estimate."""

    @property
    def case_id(self) -> str:
        """What names the estimate's case in LangSmith: its bill's number and
        title, as a slug of at most `ID_LENGTH` characters, cut before the
        first word that does not fit ('hr-2102-sample-act-of-2026'). Two bills
        with one title have ids of their own."""
        return slugify(
            self.title,
            max_length=ID_LENGTH,
            word_boundary=True,
            save_order=True,
            replacements=[["H.R.", "hr"]],
        )

    @property
    def example_id(self) -> uuid.UUID:
        """The id of the LangSmith example of the estimate's case, derived
        from `case_id` under `NAMESPACE`."""
        return uuid.uuid5(NAMESPACE, self.case_id)
