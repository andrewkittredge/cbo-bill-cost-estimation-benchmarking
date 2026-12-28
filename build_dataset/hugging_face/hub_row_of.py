from langsmith.schemas import Example

from build_dataset.example.expected import EXPECTED_ADAPTER
from build_dataset.hugging_face.hub_row import HubRow


def hub_row_of(example: Example) -> HubRow:
    """Turn an example of the LangSmith dataset into a row of the Hugging Face one.

    Args:
        example: The example `example_of` made of a case.

    Returns:
        The row: the case's id and the day CBO published its estimate, the
        example's inputs (`bill`, `version`, `bill_url`, `bill_text`),
        then CBO's estimate: its `cbo_url`, the At a Glance box (`periods`
        and its four rows) and the estimate in its page as `cbo_page`.

    Raises:
        pydantic.ValidationError: If the example's outputs are not an
            `Expected`, or a column's value is not of its type.
    """
    metadata = example.metadata or {}
    inputs = example.inputs or {}
    expected = EXPECTED_ADAPTER.validate_python(example.outputs)
    glance = expected.cbo
    return HubRow(
        id=metadata["case"],
        published=metadata["published"],
        bill=inputs["bill"],
        version=inputs["version"],
        bill_url=inputs["bill_url"],
        bill_text=inputs["bill_text"],
        cbo_url=expected.cbo_url,
        periods=glance.periods,
        direct_spending=glance.direct_spending,
        revenues=glance.revenues,
        deficit=glance.deficit,
        spending_subject_to_appropriation=glance.spending_subject_to_appropriation,
        cbo_page=expected.page,
    )
