from pathlib import Path

from agent.models.at_a_glance_table import AtAGlanceTable
from evals.cbo.markdown.template import template

# The page's layout, a Jinja template beside this file.
PATH = Path(__file__).with_name("glance.md.jinja")
TEMPLATE = template(PATH)


def glance_markdown(glance: AtAGlanceTable) -> str:
    """Write a predicted At a Glance table as markdown, as CBO lays the box out.

    Args:
        glance: The table.

    Returns:
        The bill and its version, the table's four rows over its three
        periods, then the basis of the figures.
    """
    return TEMPLATE.render(glance=glance)
