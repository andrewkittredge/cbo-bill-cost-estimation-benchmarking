from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from agent.models.cost_estimate import CostEstimate
from evals.cbo.judges.compare_models.amount_text import amount_text
from evals.cbo.judges.compare_models.cell import cell
from evals.cbo.judges.compare_models.comparison import Comparison

# The comparison's layout, a Jinja template beside this file. Its filters:
# `amount` writes an amount as a cost estimate's tables do, and `cell` makes
# a text safe for a table's cell.
FOLDER = Path(__file__).parent
ENVIRONMENT = Environment(
    loader=FileSystemLoader(FOLDER),
    undefined=StrictUndefined,
    trim_blocks=True,
    lstrip_blocks=True,
    autoescape=False,
)
ENVIRONMENT.filters["amount"] = amount_text
ENVIRONMENT.filters["cell"] = cell
TEMPLATE = ENVIRONMENT.get_template("comparison.md.jinja")


def comparison_markdown(comparison: Comparison, estimate: CostEstimate) -> str:
    """Write a comparison of CBO's estimate and the agent's as markdown.

    Args:
        comparison: CBO's figures and its components, each matched to one
            of the agent's or to none.
        estimate: The agent's estimate.

    Returns:
        At a Glance with CBO's amount beside the agent's for each period,
        then a table with one row per component: CBO's amount beside the
        agent's over the same fiscal years. The agent's amounts are the
        estimate's own, not Claude's copy of them.
    """
    glance = estimate.at_a_glance
    rows = [
        ("Direct Spending (Outlays)", comparison.direct_spending, glance.direct_spending),
        ("Revenues", comparison.revenues, glance.revenues),
        ("Increase or Decrease (-) in the Deficit", comparison.deficit, glance.deficit),
        (
            "Spending Subject to Appropriation (Outlays)",
            comparison.spending_subject_to_appropriation,
            glance.spending_subject_to_appropriation,
        ),
    ]
    return TEMPLATE.render(
        comparison=comparison,
        estimate=estimate,
        rows=rows,
        cbo_first=comparison.first_year,
        agent_first=estimate.outline.first_year,
    )
