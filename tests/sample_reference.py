from typing import Any

from evals.cbo.dataset.example.expected import EXPECTED_ADAPTER, Expected
from tests.sample_cbo import sample_cbo

CBO_URL = "https://www.cbo.gov/publication/1"


def sample_reference() -> dict[str, Any]:
    """CBO's estimate of the sample bill, as the dict LangSmith passes an evaluator.

    Its headline figure is the deficit over ten years, 130.
    """
    cbo = sample_cbo()
    expected = Expected(
        cbo_url=CBO_URL,
        cbo=cbo,
        page="# H.R. 1, Sample Act",
        CBO_estimate=130,
        periods=cbo.periods,
    )
    return EXPECTED_ADAPTER.dump_python(expected)
