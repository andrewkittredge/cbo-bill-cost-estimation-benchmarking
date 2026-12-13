from pathlib import Path

from markdown_it import MarkdownIt

from agent.models.markdown.template import template
from evals.cbo.report.comparison import Comparison

# The page's layout, a Jinja template beside this file.
PATH = Path(__file__).with_name("comparison.html.jinja")
TEMPLATE = template(PATH)

# Writes the judge's explanation, which is markdown, as HTML. Any HTML in
# it is written as text, not markup.
OPTIONS = {"html": False}
COMMONMARK = MarkdownIt("commonmark", OPTIONS)
MARKDOWN = COMMONMARK.enable("table")


def comparison_html(title: str, comparisons: list[Comparison]) -> str:
    """Write a case's runs in an experiment as a page of HTML.

    Args:
        title: The page's title: the case and the experiment.
        comparisons: The case's runs.

    Returns:
        The page: for each run, the At a Glance box of CBO's estimate on
        the left and the agent's table on the right, or that the run
        failed, then the judge's explanation of why the two deficits
        differ, where there is one. CBO's columns are headed as its box prints them, the
        agent's by the years counted from its own first fiscal year.
    """
    return TEMPLATE.render(title=title, comparisons=comparisons, markdown=MARKDOWN)
