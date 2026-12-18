from pydantic import TypeAdapter
from pydantic.dataclasses import dataclass

from build_dataset.reference.reference import Reference


@dataclass
class Expected(Reference):
    """An example's reference outputs: CBO's estimate, and two columns read from it."""

    CBO_estimate: float
    """CBO's headline figure in millions of dollars: what the evaluator scores
    the agent against."""

    periods: list[str]
    """The headings of the three columns of CBO's At a Glance box."""


EXPECTED_ADAPTER = TypeAdapter(Expected)
"""Reads an example's outputs from the dict LangSmith keeps, and writes them as
it."""
