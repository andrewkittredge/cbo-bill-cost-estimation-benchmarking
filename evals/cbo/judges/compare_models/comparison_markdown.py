from pathlib import Path

from agent.models.glance import Glance
from evals.cbo.judges.compare_models.comparison import Comparison
from evals.cbo.markdown.template import template

# The comparison's layout, a Jinja template beside this file.
PATH = Path(__file__).with_name("comparison.md.jinja")
TEMPLATE = template(PATH)


def comparison_markdown(comparison: Comparison, glance: Glance) -> str:
    """Write CBO's At a Glance figures beside the agent's, as markdown.

    Args:
        comparison: CBO's figures.
        glance: The agent's table.

    Returns:
        The At a Glance table with CBO's amount beside the agent's for each
        period. The periods are counted from each estimate's own first
        fiscal year.
    """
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
        rows=rows,
        cbo_first=comparison.first_year,
        agent_first=glance.first_year,
    )
