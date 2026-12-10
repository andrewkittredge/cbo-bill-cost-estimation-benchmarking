from pathlib import Path

from agent.models.glance import Glance
from evals.cbo.dataset.cbo_glance import CboGlance
from evals.cbo.markdown.template import template

# The comparison's layout, a Jinja template beside this file.
PATH = Path(__file__).with_name("comparison.md.jinja")
TEMPLATE = template(PATH)


def comparison_markdown(cbo: CboGlance, glance: Glance) -> str:
    """Write CBO's At a Glance figures beside the agent's, as markdown.

    Args:
        cbo: CBO's figures.
        glance: The agent's table.

    Returns:
        The At a Glance table with CBO's amount beside the agent's for each
        period. CBO's columns are headed as its box prints them, the
        agent's by the years counted from its own first fiscal year.
    """
    rows = [
        ("Direct Spending (Outlays)", cbo.direct_spending, glance.direct_spending),
        ("Revenues", cbo.revenues, glance.revenues),
        ("Increase or Decrease (-) in the Deficit", cbo.deficit, glance.deficit),
        (
            "Spending Subject to Appropriation (Outlays)",
            cbo.spending_subject_to_appropriation,
            glance.spending_subject_to_appropriation,
        ),
    ]
    return TEMPLATE.render(
        rows=rows,
        cbo_periods=cbo.periods,
        agent_first=glance.first_year,
    )
