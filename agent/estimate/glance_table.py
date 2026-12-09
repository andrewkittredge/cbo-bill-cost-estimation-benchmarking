from tabulate import tabulate

from agent.estimate.amount_text import amount_text
from agent.estimate.glance import Glance
from agent.estimate.period_label import period_label
from agent.estimate.periods import FIVE_YEARS, TEN_YEARS
from agent.estimate.windows import Windows
from agent.models.outline import Outline

# The rows of At a Glance, as a cost estimate labels them.
DIRECT_SPENDING = "Direct Spending (Outlays)"
REVENUES = "Revenues"
DEFICIT = "Increase or Decrease (-) in the Deficit"
APPROPRIATED = "Spending Subject to Appropriation (Outlays)"

# Its questions, in the estimate's order.
PAY_AS_YOU_GO = "Statutory pay-as-you-go procedures apply?"
LONG_TERM_SPENDING = """\
Increases net direct spending in any of the four consecutive 10-year periods \
beginning in {year}?"""
LONG_TERM_DEFICITS = """\
Increases on-budget deficits in any of the four consecutive 10-year periods \
beginning in {year}?"""
INTERGOVERNMENTAL = "Contains intergovernmental mandate?"
PRIVATE_SECTOR = "Contains private-sector mandate?"

FOOTNOTE = "\\* = between zero and $500,000."


def amounts_row(label: str, windows: Windows) -> list[str]:
    """One row of the box's figures: its label, then the amount over each period."""
    first = amount_text(windows.first)
    five = amount_text(windows.five)
    ten = amount_text(windows.ten)
    return [label, first, five, ten]


def answer_row(question: str, answer: bool) -> list[str]:
    """One of the box's questions with its answer, Yes or No."""
    said = "Yes" if answer else "No"
    return [question, said]


def glance_table(outline: Outline, glance: Glance) -> str:
    """Write an estimate's At a Glance box as markdown.

    Args:
        outline: The estimate's outline, for its first year and the answers
            to the box's questions.
        glance: The box's figures.

    Returns:
        The table of amounts by period, the table of questions and answers,
        and the footnote that explains the asterisk.
    """
    first_year = outline.first_year
    headers = [
        "By Fiscal Year, Millions of Dollars",
        period_label(first_year, 1),
        period_label(first_year, FIVE_YEARS),
        period_label(first_year, TEN_YEARS),
    ]
    amounts = [
        amounts_row(DIRECT_SPENDING, glance.direct_spending),
        amounts_row(REVENUES, glance.revenues),
        amounts_row(DEFICIT, glance.deficit),
        amounts_row(APPROPRIATED, glance.spending_subject_to_appropriation),
    ]
    figures = tabulate(amounts, headers, tablefmt="pipe", disable_numparse=True)
    later = first_year + TEN_YEARS
    long_term_spending = LONG_TERM_SPENDING.format(year=later)
    long_term_deficits = LONG_TERM_DEFICITS.format(year=later)
    answers = [
        answer_row(long_term_spending, outline.increases_long_term_direct_spending),
        answer_row(PAY_AS_YOU_GO, outline.pay_as_you_go_applies),
        answer_row(long_term_deficits, outline.increases_long_term_deficits),
        answer_row(INTERGOVERNMENTAL, outline.intergovernmental_mandate),
        answer_row(PRIVATE_SECTOR, outline.private_sector_mandate),
    ]
    questions = tabulate(answers, ["", ""], tablefmt="pipe", disable_numparse=True)
    return f"{figures}\n\n{questions}\n\n{FOOTNOTE}"
