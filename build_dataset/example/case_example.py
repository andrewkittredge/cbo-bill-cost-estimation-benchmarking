from uuid import UUID

from pydantic import TypeAdapter
from pydantic.dataclasses import dataclass

from build_dataset.example.expected import Expected
from build_dataset.example.inputs import Inputs
from build_dataset.example.metadata import Metadata


@dataclass
class CaseExample:
    """The LangSmith example of a case, before it is written to the dataset."""

    id: UUID
    """The example's id (the `Estimate`'s `example_id`)."""

    inputs: Inputs
    """What the agent is given of the case."""

    outputs: Expected
    """CBO's estimate of the case, and the two columns read from it."""

    metadata: Metadata
    """What names the case."""


CASE_EXAMPLE_ADAPTER = TypeAdapter(CaseExample)
"""Writes an example as the dict LangSmith makes one from."""
