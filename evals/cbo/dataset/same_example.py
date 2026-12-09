from typing import Any

from langsmith.schemas import Example


def same_example(saved: Example, wanted: dict[str, Any]) -> bool:
    """Whether a saved example already holds what its case says.

    Args:
        saved: The example in the LangSmith dataset.
        wanted: The example `example_of` makes from the case.

    Returns:
        True if the inputs, the outputs and the case's metadata are the same.
        Metadata LangSmith added itself is ignored.
    """
    metadata = saved.metadata or {}
    kept = {key: metadata.get(key) for key in wanted["metadata"]}
    return (
        saved.inputs == wanted["inputs"]
        and saved.outputs == wanted["outputs"]
        and kept == wanted["metadata"]
    )
