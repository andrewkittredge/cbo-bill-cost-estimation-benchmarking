from dataclasses import dataclass

from agent.models.at_a_glance_table import AtAGlanceTable
from evals.cbo.dataset.reference.reference import Reference


@dataclass
class Comparison:
    """One run of a case, as the experiment's page shows it: CBO's estimate and the agent's."""

    # The case's id.
    case: str
    # CBO's estimate.
    reference: Reference
    # The agent's table. None: the run failed.
    glance: AtAGlanceTable | None
