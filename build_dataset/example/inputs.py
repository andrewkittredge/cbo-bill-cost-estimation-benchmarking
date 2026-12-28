from pydantic.dataclasses import dataclass


@dataclass
class Inputs:
    """An example's inputs: what the agent is given of the case."""

    bill: str
    """The bill's number and title."""

    version: str
    """The version of the bill CBO scored, as CBO's list describes it."""

    bill_url: str
    """Where govinfo.gov publishes the text of that version."""

    bill_text: str
    """The text read from there, as Markdown."""
