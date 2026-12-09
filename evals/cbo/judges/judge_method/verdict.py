from typing import Annotated

from pydantic import BaseModel, Field


class Verdict(BaseModel):
    """The judge's answer: how close an estimate's method is to CBO's."""

    read_estimate: Annotated[
        bool,
        Field(description="Whether you fetched CBO's estimate and it says how its figure was worked out."),
    ]
    comment: Annotated[
        str,
        Field(
            description="""\
Two to five plain sentences with no markup: what CBO's estimate rests on, \
what the analyst's rests on, and where the two part. If you could not read \
the estimate, why not."""
        ),
    ]
    method_match: Annotated[
        int,
        Field(description="The mark, from 1 (a different method) to 5 (CBO's method)."),
    ]
