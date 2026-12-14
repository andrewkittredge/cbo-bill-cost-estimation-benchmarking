import uuid
from typing import Any

from evals.cbo.dataset.cases.case import Case
from evals.cbo.dataset.example.expected import EXPECTED_ADAPTER, Expected
from evals.cbo.dataset.reference.reference import Reference

# Example ids are derived from case ids under this namespace, so a case keeps
# its example (and its history in LangSmith) from one sync to the next.
NAMESPACE = uuid.UUID("a9a07482-067b-4c92-a8fa-b82aca950e3f")


def example_of(case: Case, bill_text: str, reference: Reference) -> dict[str, Any]:
    """Turn a case into the LangSmith example that holds it.

    Args:
        case: The case.
        bill_text: The text of the case's bill, read from its `bill_url`.
        reference: CBO's estimate of the case's bill.

    Returns:
        The example: its id, the question and the bill's text (with its
        address) as inputs, an `Expected` as outputs (CBO's estimate: its
        address, page and At a Glance box; then `CBO_estimate`, the case's
        headline figure, and `periods`, the headings of the box's three
        columns), and what else names the case as metadata.
    """
    expected = Expected(
        cbo_url=reference.cbo_url,
        cbo=reference.cbo,
        page=reference.page,
        CBO_estimate=case.cbo_millions,
        periods=reference.cbo.periods,
    )
    return {
        "id": uuid.uuid5(NAMESPACE, case.id),
        "inputs": {
            "question": case.question,
            "bill_url": case.bill_url,
            "bill_text": bill_text,
        },
        "outputs": EXPECTED_ADAPTER.dump_python(expected),
        "metadata": {"case": case.id, "bill": case.bill, "published": case.published},
    }
