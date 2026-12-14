import uuid
from pathlib import Path
from typing import Any

from build_dataset.example.expected import EXPECTED_ADAPTER, Expected
from build_dataset.find_cases.estimate import Estimate
from build_dataset.reference.reference import Reference

# Example ids are derived from case ids under this namespace, so a case's
# example can be found from its id (the experiment's `--case`).
NAMESPACE = uuid.UUID("a9a07482-067b-4c92-a8fa-b82aca950e3f")

# What the agent is asked, with the bill and the version CBO scored to fill in.
QUESTION_PATH = Path(__file__).with_name("question.md")
QUESTION_TEMPLATE = QUESTION_PATH.read_text(encoding="utf-8").strip()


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
        The example: its id, the question (the At a Glance table of a cost
        estimate of the bill, in the version CBO scored) and the bill's text
        (with its address) as inputs, an `Expected` as outputs (CBO's
        estimate: its address, page and At a Glance box; then
        `CBO_estimate`, the headline figure, and `periods`, the headings of
        the box's three columns), and what else names the case as metadata.
    """
    version = estimate.description[0].lower() + estimate.description[1:]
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
            "question": QUESTION_TEMPLATE.format(bill=estimate.title, version=version),
            "bill_url": bill_url,
            "bill_text": bill_text,
        },
        "outputs": EXPECTED_ADAPTER.dump_python(expected),
        "metadata": {"case": case_id, "bill": estimate.title, "published": estimate.published},
    }
