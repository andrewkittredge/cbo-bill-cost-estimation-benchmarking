from typing import Any

from pydantic import TypeAdapter

from build_dataset.example.expected import Expected
from tests.sample_cbo import sample_cbo

CBO_URL = "https://www.cbo.gov/publication/1"

EXPECTED_ADAPTER = TypeAdapter(Expected)


def sample_reference() -> dict[str, Any]:
    """CBO's estimate of the sample bill, as the dict LangSmith passes an evaluator.

    Its direct spending over ten years is 130, its spending subject to
    appropriation over five 659.
    """
    cbo = sample_cbo()
    expected = Expected(
        cbo_url=CBO_URL,
        cbo=cbo,
        page="# H.R. 1, Sample Act",
        CBO_direct_spending=130,
        CBO_spending_subject_to_appropriation=659,
        periods=cbo.periods,
    )
    return EXPECTED_ADAPTER.dump_python(expected)
