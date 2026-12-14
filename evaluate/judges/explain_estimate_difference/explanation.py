from pydantic import BaseModel, ConfigDict


class Explanation(BaseModel):
    """Claude's answer: why the agent's deficit differs from CBO's.

    The field's docstring is its description in the answer form Claude is
    given, so it is written for Claude.
    """

    model_config = ConfigDict(use_attribute_docstrings=True)

    explanation: str
    """Why the analyst's change in the deficit differs from CBO's, as plain
    Markdown in under 300 words: the two figures and the main reason first,
    then each cause."""
