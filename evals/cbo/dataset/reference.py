from dataclasses import dataclass


@dataclass
class Reference:
    """What an estimate is compared with: an example's reference outputs."""

    # The estimate's page on cbo.gov, which the evaluators read CBO's
    # figures and method from.
    cbo_url: str
