from typing import Any

from langsmith.schemas import Example


def row_of(example: Example) -> dict[str, Any]:
    """Turn an example of the LangSmith dataset into a row of the Hugging Face one.

    Args:
        example: The example `example_of` made of a case.

    Returns:
        The row: the case's id, its bill and the day CBO published its
        estimate, the example's inputs (`question`, `bill_url`, `bill_text`),
        then CBO's estimate: its `cbo_url`, the At a Glance box (`periods`
        and its four rows, each with `first`, `five` and `ten`) and the
        estimate in its page as `cbo_page`.
    """
    metadata = example.metadata or {}
    inputs = example.inputs or {}
    outputs = example.outputs or {}
    return {
        "id": metadata["case"],
        "bill": metadata["bill"],
        "published": metadata["published"],
        **inputs,
        "cbo_url": outputs["cbo_url"],
        **outputs["cbo"],
        "cbo_page": outputs["page"],
    }
