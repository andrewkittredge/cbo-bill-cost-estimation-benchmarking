from build_dataset.example.case_example import CaseExample
from build_dataset.example.expected import Expected
from build_dataset.example.inputs import Inputs
from build_dataset.example.metadata import Metadata
from build_dataset.find_cases.estimate import Estimate
from build_dataset.reference.reference import Reference


def lang_smith_example(
    estimate: Estimate,
    bill_url: str,
    bill_text: str,
    reference: Reference,
    cbo_millions: float,
    specified_authorization: bool,
) -> CaseExample:
    """Turn an estimate in CBO's list into the LangSmith example of its case.

    Args:
        estimate: The estimate, as CBO's list has it.
        bill_url: Where govinfo.gov publishes the text of the estimate's bill.
        bill_text: The text read from there.
        reference: CBO's estimate, read from its page.
        cbo_millions: CBO's headline figure in millions of dollars: positive
            for a cost, negative for a saving.
        specified_authorization: Whether that figure is the spending of
            amounts the law names in dollars (`headline_source_of`).

    Returns:
        The example: its id, the bill, the version CBO scored and the
        bill's text (with its address) as inputs, an `Expected` as outputs (CBO's
        estimate: its address, page and At a Glance box; then
        `CBO_estimate`, the headline figure, and `periods`, the headings of
        the box's three columns), and what else names the case as metadata,
        with the headline figure again and whether it is a specified
        authorization.
    """
    inputs = Inputs(
        bill=estimate.title,
        version=estimate.description,
        bill_url=bill_url,
        bill_text=bill_text,
    )
    expected = Expected(
        cbo_url=reference.cbo_url,
        cbo=reference.cbo,
        page=reference.page,
        CBO_estimate=cbo_millions,
        periods=reference.cbo.periods,
    )
    metadata = Metadata(
        case=estimate.case_id,
        bill=estimate.title,
        published=estimate.published,
        CBO_estimate=cbo_millions,
        specified_authorization=specified_authorization,
    )
    return CaseExample(id=estimate.example_id, inputs=inputs, outputs=expected, metadata=metadata)
