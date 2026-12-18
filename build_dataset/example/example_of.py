import uuid
from typing import Any

from build_dataset.example.expected import EXPECTED_ADAPTER, Expected
from build_dataset.find_cases.estimate import Estimate
from build_dataset.reference.reference import Reference

NAMESPACE = uuid.UUID("b19a452e-7a95-47cc-82f5-00f6ca8f6989")
"""Example ids are derived from case ids under this namespace, so a case's
example can be found from its id (the experiment's `--case`)."""


def example_of(
    case_id: str,
    estimate: Estimate,
    bill_url: str,
    bill_text: str,
    reference: Reference,
    cbo_millions: float,
) -> dict[str, Any]:
    """Turn an estimate in CBO's list into the LangSmith example of its case.

    Args:
        case_id: What names the case in LangSmith.
        estimate: The estimate, as CBO's list has it.
        bill_url: Where govinfo.gov publishes the text of the estimate's bill.
        bill_text: The text read from there.
        reference: CBO's estimate, read from its page.
        cbo_millions: CBO's headline figure in millions of dollars: positive
            for a cost, negative for a saving.

    Returns:
        The example: its id, the bill, the version CBO scored and the
        bill's text (with its address) as inputs, an `Expected` as outputs (CBO's
        estimate: its address, page and At a Glance box; then
        `CBO_estimate`, the headline figure, and `periods`, the headings of
        the box's three columns), and what else names the case as metadata.
    """
    expected = Expected(
        cbo_url=reference.cbo_url,
        cbo=reference.cbo,
        page=reference.page,
        CBO_estimate=cbo_millions,
        periods=reference.cbo.periods,
    )
    return {
        "id": uuid.uuid5(NAMESPACE, case_id),
        "inputs": {
            "bill": estimate.title,
            "version": estimate.description,
            "bill_url": bill_url,
            "bill_text": bill_text,
        },
        "outputs": EXPECTED_ADAPTER.dump_python(expected),
        "metadata": {"case": case_id, "bill": estimate.title, "published": estimate.published},
    }
