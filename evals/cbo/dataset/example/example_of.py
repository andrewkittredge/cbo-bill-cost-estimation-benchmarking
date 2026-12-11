import uuid
from typing import Any

from evals.cbo.dataset.cases.case import Case
from evals.cbo.dataset.reference.reference import Reference
from evals.cbo.dataset.reference.reference_of import REFERENCE_ADAPTER

# Example ids are derived from case ids under this namespace, so a case keeps
# its example (and its history in LangSmith) from one sync to the next.
NAMESPACE = uuid.UUID("a9a07482-067b-4c92-a8fa-b82aca950e3f")


def example_of(case: Case, reference: Reference) -> dict[str, Any]:
    """Turn a case into the LangSmith example that holds it.

    Args:
        case: The case.
        reference: CBO's estimate of the case's bill.

    Returns:
        The example: its id, the question as inputs, CBO's estimate (its
        address, page and At a Glance box) as outputs, and what else names the case as metadata.
    """
    return {
        "id": uuid.uuid5(NAMESPACE, case.id),
        "inputs": {"question": case.question},
        "outputs": REFERENCE_ADAPTER.dump_python(reference),
        "metadata": {"case": case.id, "bill": case.bill, "published": case.published},
    }
