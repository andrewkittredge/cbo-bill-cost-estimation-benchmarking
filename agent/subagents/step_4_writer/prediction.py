from pathlib import Path

from common.answer_form import AnswerForm
from common.at_a_glance.at_a_glance_table import AtAGlanceTable
from common.load_jinja_template import load_jinja_template

PATH = Path(__file__).with_name("prediction.md.jinja")
"""The Jinja template, beside this file, of the prediction's layout as a page."""

TEMPLATE = load_jinja_template(PATH)
"""The layout of the prediction as a page."""


class Prediction(AnswerForm):
    """A prediction of CBO's cost estimate of a bill: its At a Glance table, and the basis of the figures.

    Each field's docstring is its description in the answer form Claude is
    given, so it is written for Claude.
    """

    bill: str
    """The bill's number and title: 'H.R. 3168, National Earthquake Hazards
    Reduction Program Reauthorization Act of 2026'."""

    version: str
    """The version estimated, as a cost estimate heads it: 'As ordered
    reported by the House Committee on Science, Space, and Technology on
    July 21, 2026'."""

    table: AtAGlanceTable
    """The estimate's At a Glance table."""

    basis: str
    """The basis of the figures, as one or two plain paragraphs with no
    markup: which provisions change the budget, the main figures each row
    rests on and where they came from, the assumptions about timing, and
    what makes the figures uncertain."""

    def markdown(self) -> str:
        """Write the prediction as markdown, as CBO lays the box out.

        Returns:
            The bill and its version, the table's three rows under its
            three columns, then the basis of the figures.
        """
        return TEMPLATE.render(prediction=self)
