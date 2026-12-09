from pydantic import BaseModel, ConfigDict

from evals.cbo.compare_models.line import Line


class Comparison(BaseModel):
    """Claude's answer: CBO's model, set beside the analyst's line by line.

    Each field's docstring is its description in the answer form Claude is
    given, so it is written for Claude.
    """

    model_config = ConfigDict(use_attribute_docstrings=True)

    read_estimate: bool
    """Whether you fetched CBO's estimate and it says how its figure was
    worked out."""

    comment: str
    """If you could not read the estimate, why not, in one or two plain
    sentences. Otherwise empty."""

    cbo_formula: str
    """CBO's estimate as formulas, one 'name = expression' per line, the
    headline figure first: arithmetic over snake_case names. Empty if you
    could not read the estimate."""

    lines: list[Line]
    """One entry per quantity: first every name in cbo_formula, in the order
    of the formula, then each of the analyst's variables that matches none
    of them. Empty if you could not read the estimate."""
