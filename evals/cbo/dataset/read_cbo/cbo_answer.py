from pydantic import BaseModel, ConfigDict

from evals.cbo.dataset.reference.cbo_glance import CboGlance


class CboAnswer(BaseModel):
    """Claude's answer: the At a Glance box of an estimate, or why it could not be read.

    Each field's docstring is its description in the answer form Claude is
    given, so it is written for Claude.
    """

    model_config = ConfigDict(use_attribute_docstrings=True)

    glance: CboGlance | None
    """The box, copied from the estimate. null if you could not read it."""

    problem: str
    """If you could not read the box, why not, in one or two plain
    sentences. Otherwise empty."""
