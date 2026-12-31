from agent.subagents.step_4_writer.prediction import Prediction
from common.at_a_glance.at_a_glance_table import AtAGlanceTable
from common.at_a_glance.windows import Windows


def sample_glance() -> Prediction:
    """A prediction with a figure in every row of its table, revenues too small to show."""
    table = AtAGlanceTable(
        periods=["2027", "2027-2031", "2027-2036"],
        direct_spending=Windows(first=10.0, five=50.0, ten=100.0),
        revenues=Windows(first=0.2, five=1.0, ten=2.0),
        spending_subject_to_appropriation=Windows(first=67.0, five=426.0, ten=460.0),
    )
    return Prediction(
        bill="H.R. 1, Sample Act",
        version="As ordered reported on July 21, 2026",
        table=table,
        basis="Based on historical spending patterns.",
    )
