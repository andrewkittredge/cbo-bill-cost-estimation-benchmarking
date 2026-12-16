from pydantic import BaseModel, ConfigDict


class Explanation(BaseModel):
    """Claude's answer: why the agent's figure differs from CBO's headline figure.

    The field's docstring is its description in the answer form Claude is
    given, so it is written for Claude.
    """

    model_config = ConfigDict(use_attribute_docstrings=True)

    explanation: str
    """Why the analyst's amount for the figure to explain differs from CBO's,
    as plain Markdown in under 300 words: the row, the two figures and the
    main reason first, then each cause."""
