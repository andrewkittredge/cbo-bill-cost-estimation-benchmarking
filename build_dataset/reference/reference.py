from pydantic import TypeAdapter
from pydantic.dataclasses import dataclass

from build_dataset.reference.cbo_glance import CboGlance


@dataclass
class Reference:
    """What a prediction is compared with: an example's reference outputs."""

    cbo_url: str
    """The estimate's page on cbo.gov."""

    cbo: CboGlance
    """The At a Glance box of CBO's estimate, read from its page."""

    page: str
    """The estimate in its page (the section "Estimate": the box and the text),
    as the API's web fetch returned it: Markdown."""


REFERENCE_ADAPTER = TypeAdapter(Reference)
"""Reads a reference from the dict LangSmith keeps, and writes one as it."""
