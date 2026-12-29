from agent.subagents.step_4_writer.at_a_glance_table import AtAGlanceTable
from agent.subagents.step_4_writer.windows import Windows


def sample_glance() -> AtAGlanceTable:
    """A predicted table with a figure in every row, revenues too small to show."""
    return AtAGlanceTable(
        bill="H.R. 1, Sample Act",
        version="As ordered reported on July 21, 2026",
        first_year=2027,
        direct_spending=Windows(first=10.0, five=50.0, ten=100.0),
        revenues=Windows(first=0.2, five=1.0, ten=2.0),
        spending_subject_to_appropriation=Windows(first=67.0, five=426.0, ten=460.0),
        basis="Based on historical spending patterns.",
    )
