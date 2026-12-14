from pydantic import TypeAdapter
from pydantic.dataclasses import dataclass

from evals.cbo.dataset.reference.reference import Reference


@dataclass
class Expected(Reference):
    """An example's reference outputs: CBO's estimate, and two columns read from it."""

    # CBO's headline figure in millions of dollars, the case's `cbo_millions`:
    # what the evaluator scores the agent against.
    CBO_estimate: float
    # The headings of the three columns of CBO's At a Glance box.
    periods: list[str]


# Reads an example's outputs from the dict LangSmith keeps, and writes them as it.
EXPECTED_ADAPTER = TypeAdapter(Expected)
