from pathlib import Path

from agent.subagents.step_4_writer.template import template
from at_a_glance.at_a_glance_table import AtAGlanceTable

PATH = Path(__file__).with_name("comparison.md.jinja")
"""The Jinja template, beside this file, of the comparison's layout."""

TEMPLATE = template(PATH)
"""The comparison's layout."""


def comparison_markdown(cbo: AtAGlanceTable, agent: AtAGlanceTable) -> str:
    """Write CBO's At a Glance figures beside the agent's, as markdown.

    Args:
        cbo: CBO's table.
        agent: The agent's.

    Returns:
        CBO's At a Glance table on the left and the agent's on the right,
        each with its own row labels and its own column headings. Markdown
        cannot set two tables side by side, so they are one, with an empty
        column between them.
    """
    return TEMPLATE.render(cbo=cbo, agent=agent)
