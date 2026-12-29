from pathlib import Path

from agent.models.markdown.template import template
from agent.subagents.step_4_writer.at_a_glance_table import AtAGlanceTable
from build_dataset.reference.cbo_glance import CboGlance

PATH = Path(__file__).with_name("comparison.md.jinja")
"""The Jinja template, beside this file, of the comparison's layout."""

TEMPLATE = template(PATH)
"""The comparison's layout."""


def comparison_markdown(cbo: CboGlance, glance: AtAGlanceTable) -> str:
    """Write CBO's At a Glance figures beside the agent's, as markdown.

    Args:
        cbo: CBO's figures.
        glance: The agent's table.

    Returns:
        CBO's At a Glance table on the left and the agent's on the right,
        each with its own row labels. Markdown cannot set two tables side by
        side, so they are one, with an empty column between them. CBO's
        columns are headed as its box prints them, the agent's by the years
        counted from its own first fiscal year.
    """
    return TEMPLATE.render(cbo=cbo, glance=glance)
