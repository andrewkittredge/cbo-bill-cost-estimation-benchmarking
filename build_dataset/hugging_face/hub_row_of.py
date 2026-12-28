from langsmith.schemas import Example

from build_dataset.example.expected import EXPECTED_ADAPTER
from build_dataset.hugging_face.hub_row import HubRow


def hub_row_of(example: Example) -> HubRow:
    """Turn an example of the LangSmith dataset into a row of the Hugging Face one.

    Args:
        example: The example `lang_smith_example` made of a case.

    Returns:
        The row: the case's id and the day CBO published its estimate
        (`cbo_estimate_published`), the example's inputs (`bill`, its
        `version` as `bill_version`, `bill_url`, `bill_text`), then CBO's
        estimate: its `cbo_url` as `cbo_estimate_url`, the At a Glance box
        (`cbo_at_a_glance`, nested as the example's `cbo` is) and the
        estimate in its page as `cbo_estimate_text`.

    Raises:
        pydantic.ValidationError: If the example's outputs are not an
            `Expected`, or a column's value is not of its type.
    """
    metadata = example.metadata or {}
    inputs = example.inputs or {}
    expected = EXPECTED_ADAPTER.validate_python(example.outputs)
    return HubRow(
        id=metadata["case"],
        cbo_estimate_published=metadata["published"],
        bill=inputs["bill"],
        bill_version=inputs["version"],
        bill_url=inputs["bill_url"],
        bill_text=inputs["bill_text"],
        cbo_estimate_url=expected.cbo_url,
        cbo_at_a_glance=expected.cbo,
        cbo_estimate_text=expected.page,
    )
