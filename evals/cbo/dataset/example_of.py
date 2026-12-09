import uuid
from dataclasses import asdict
from typing import Any

from evals.cbo.dataset.case import Case
from evals.cbo.dataset.reference import Reference

# Example ids are derived from case ids under this namespace, so a case keeps
# its example (and its history in LangSmith) from one sync to the next.
NAMESPACE = uuid.UUID("3b9d5c1e-7a24-4f6b-8c0d-91e2a4b6c8f3")


def example_of(case: Case) -> dict[str, Any]:
    """Turn a case into the LangSmith example that holds it.

    Args:
        case: The case.

    Returns:
        The example: its id, the question as inputs, CBO's figure and its
        estimate's page as outputs, and what else names the case as metadata.
    """
    reference = Reference(cbo_millions=case.cbo_millions, cbo_url=case.cbo_url)
    return {
        "id": uuid.uuid5(NAMESPACE, case.id),
        "inputs": {"question": case.question},
        "outputs": asdict(reference),
        "metadata": {
            "case": case.id,
            "bill": case.bill,
            "period": case.period,
            "published": case.published,
        },
    }
