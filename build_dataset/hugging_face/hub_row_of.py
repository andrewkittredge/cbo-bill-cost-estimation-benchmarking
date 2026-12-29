from langsmith.schemas import Example

from build_dataset.hugging_face.hub_row import HubRow
from build_dataset.reference.reference import REFERENCE_ADAPTER


def hub_row_of(example: Example) -> HubRow:
    """Turn an example of the LangSmith dataset into a row of the Hugging Face one.

    Args:
        example: The example `lang_smith_example` made of a case.

    Returns:
        The row: the case's id and the day CBO published its estimate
        (`cbo_estimate_published`), the example's inputs (`bill`, its
        `version` as `bill_version`, `bill_url`, `bill_text`), then CBO's
        estimate: its `cbo_url` as `cbo_estimate_url`, the At a Glance table
        (`cbo_at_a_glance`, nested as the example's `cbo` is) and the
        estimate in its page as `cbo_estimate_text`.

    Raises:
        pydantic.ValidationError: If the example's outputs are not a
            `Reference`, or a column's value is not of its type.
    """
    metadata = example.metadata or {}
    inputs = example.inputs or {}
    reference = REFERENCE_ADAPTER.validate_python(example.outputs)
    return HubRow(
        id=metadata["case"],
        cbo_estimate_published=metadata["published"],
        bill=inputs["bill"],
        bill_version=inputs["version"],
        bill_url=inputs["bill_url"],
        bill_text=inputs["bill_text"],
        cbo_estimate_url=reference.cbo_url,
        cbo_at_a_glance=reference.cbo,
        cbo_estimate_text=reference.page,
    )
