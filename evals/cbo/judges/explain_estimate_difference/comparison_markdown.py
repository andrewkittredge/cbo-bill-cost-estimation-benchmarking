from pathlib import Path

from agent.models.at_a_glance_table import AtAGlanceTable
from agent.models.markdown.template import template
from evals.cbo.dataset.reference.cbo_glance import CboGlance

# The comparison's layout, a Jinja template beside this file.
PATH = Path(__file__).with_name("comparison.md.jinja")
TEMPLATE = template(PATH)


def comparison_markdown(cbo: CboGlance, glance: AtAGlanceTable) -> str:
    """Write CBO's At a Glance figures beside the agent's, as markdown.

    Args:
        cbo: CBO's figures.
        glance: The agent's table.

    Returns:
        The At a Glance table with CBO's amount beside the agent's for each
        period. CBO's columns are headed as its box prints them, the
        agent's by the years counted from its own first fiscal year.
    """
    return TEMPLATE.render(cbo=cbo, glance=glance)
