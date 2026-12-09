from dataclasses import dataclass


@dataclass
class Reference:
    """What a model is scored against: an example's reference outputs."""

    # CBO's headline figure in millions of dollars: positive for a cost,
    # negative for a saving.
    cbo_millions: float
    # The estimate's page on cbo.gov, which `judge_method` reads to compare
    # the model's method with CBO's.
    cbo_url: str
