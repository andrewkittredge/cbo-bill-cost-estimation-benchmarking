from pydantic import TypeAdapter
from pydantic.dataclasses import dataclass

from build_dataset.reference.cbo_glance import CboGlance


@dataclass
class Reference:
    """What a prediction is compared with: an example's reference outputs."""

    # The estimate's page on cbo.gov.
    cbo_url: str
    # The At a Glance box of that estimate, read from the page.
    cbo: CboGlance
    # The whole page, as the API's web fetch returned it: Markdown, under a
    # header of the page's metadata.
    page: str


# Reads a reference from the dict LangSmith keeps, and writes one as it.
REFERENCE_ADAPTER = TypeAdapter(Reference)
