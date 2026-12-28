from dataclasses import dataclass


@dataclass
class TextVersion:
    """One printing of a bill's text that govinfo.gov publishes."""

    kind: str
    """The stage the text is from, as 'Introduced in House', 'Reported in
    House', 'Reported to Senate' or 'Engrossed in Senate'."""

    day: str
    """The day of the printing, as '2026-07-22'."""

    package: str
    """What govinfo.gov calls the printing, as 'BILLS-119hr2102eh'."""
