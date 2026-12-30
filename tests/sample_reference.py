from typing import Any

from pydantic import TypeAdapter

from build_dataset.example.expected import Expected
from tests.sample_cbo import sample_cbo

CBO_URL = "https://www.cbo.gov/publication/1"

EXPECTED_ADAPTER = TypeAdapter(Expected)


def sample_reference() -> dict[str, Any]:
    """CBO's estimate of the sample bill, as the dict LangSmith passes an evaluator.

    Its total cost is 724, over five years, since its spending subject to
    appropriation is not estimated over ten: direct spending of 60, a loss
    of revenues of 5 and spending subject to appropriation of 659.
    """
    cbo = sample_cbo()
    expected = Expected(
        cbo_url=CBO_URL,
        cbo=cbo,
        page="# H.R. 1, Sample Act",
        CBO_total_cost=724,
        periods=cbo.periods,
    )
    return EXPECTED_ADAPTER.dump_python(expected)
