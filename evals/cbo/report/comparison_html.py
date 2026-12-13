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


def comparison_html(experiment: str, comparisons: list[Comparison]) -> str:
    """Write an experiment's results as a page of HTML.

    Args:
        experiment: The experiment's name, the page's title.
        comparisons: The experiment's runs.

    Returns:
        The page: for each run, the At a Glance box of CBO's estimate on
        the left and the agent's table on the right, or that the run
        failed, then the judge's explanation of why the two deficits
        differ, where there is one. CBO's columns are headed as its box prints them, the
        agent's by the years counted from its own first fiscal year.
    """
    return TEMPLATE.render(experiment=experiment, comparisons=comparisons, markdown=MARKDOWN)
