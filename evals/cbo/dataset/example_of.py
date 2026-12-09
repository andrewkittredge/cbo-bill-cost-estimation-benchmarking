import uuid
from dataclasses import asdict
from typing import Any

from evals.cbo.dataset.case import Case
from evals.cbo.dataset.reference import Reference

# Example ids are derived from case ids under this namespace, so a case keeps
# its example (and its history in LangSmith) from one sync to the next.
NAMESPACE = uuid.UUID("a9a07482-067b-4c92-a8fa-b82aca950e3f")


def example_of(case: Case) -> dict[str, Any]:
    """Turn a case into the LangSmith example that holds it.

    Args:
        case: The case.

    Returns:
        The example: its id, the question as inputs, the page of CBO's
        estimate as outputs, and what else names the case as metadata.
    """
    reference = Reference(cbo_url=case.cbo_url)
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
