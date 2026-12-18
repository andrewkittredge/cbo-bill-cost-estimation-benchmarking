from pydantic import BaseModel, ConfigDict


class Leak(BaseModel):
    """The page judge's answer: whether a page gives a case's answer away."""

    model_config = ConfigDict(use_attribute_docstrings=True)

    reason: str
    """One plain sentence: what the page says of the Congressional Budget Office's estimate of the bill, or that it says nothing of it."""

    reports_estimate: bool
    """Whether the page reports CBO's estimate of what the bill costs."""
