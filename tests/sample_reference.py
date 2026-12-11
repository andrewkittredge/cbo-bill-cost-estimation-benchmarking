from typing import Any

from evals.cbo.dataset.reference.reference import Reference
from evals.cbo.dataset.reference.reference_of import REFERENCE_ADAPTER
from tests.sample_cbo import sample_cbo

CBO_URL = "https://www.cbo.gov/publication/1"


def sample_reference() -> dict[str, Any]:
    """CBO's estimate of the sample bill, as the dict LangSmith passes an evaluator."""
    cbo = sample_cbo()
    reference = Reference(cbo_url=CBO_URL, cbo=cbo, page="# H.R. 1, Sample Act")
    return REFERENCE_ADAPTER.dump_python(reference)
