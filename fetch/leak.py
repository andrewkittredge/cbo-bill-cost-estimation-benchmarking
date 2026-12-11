from typing import Annotated

from pydantic import BaseModel, Field


class Leak(BaseModel):
    """The page judge's answer: whether a page gives a case's answer away."""

    reason: Annotated[
        str,
        Field(
            description="""\
One plain sentence: what the page says of the Congressional Budget Office's \
estimate of the bill, or that it says nothing of it."""
        ),
    ]
    reports_estimate: Annotated[
        bool,
        Field(description="Whether the page reports CBO's estimate of what the bill costs."),
    ]
