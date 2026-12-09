from tabulate import tabulate

from agent.estimate.amount_text import amount_text
from agent.estimate.cell import cell
from agent.estimate.glance import Glance
from agent.estimate.glance_table import APPROPRIATED, DEFICIT, DIRECT_SPENDING, REVENUES
from agent.estimate.period_label import period_label
from agent.estimate.periods import FIVE_YEARS, TEN_YEARS
from agent.estimate.windows import Windows
from agent.models.cost_estimate import CostEstimate
from evals.cbo.compare_models.comparison import Comparison
from evals.cbo.compare_models.glance_row import GlanceRow
from evals.cbo.compare_models.line_total import line_total

HEADERS = [
    "CBO's component",
    "Part of the budget",
    "Fiscal years",
    "CBO's amount",
    "Agent's component",
    "Agent's amount",
    "Note",
]

# The periods of At a Glance: how many fiscal years each column covers.
LENGTHS = (1, FIVE_YEARS, TEN_YEARS)


def glance_row(label: str, cbo: GlanceRow, agent: Windows) -> list[str]:
    """One row of At a Glance: for each period, CBO's amount then the agent's."""
    return [
        label,
        amount_text(cbo.first),
        amount_text(agent.first),
        amount_text(cbo.five),
        amount_text(agent.five),
        amount_text(cbo.ten),
        amount_text(agent.ten),
    ]


def comparison_markdown(comparison: Comparison, estimate: CostEstimate, glance: Glance) -> str:
    """Write a comparison of CBO's estimate and the agent's as markdown.

    Args:
        comparison: CBO's figures and its components, each matched to one
            of the agent's or to none.
        estimate: The agent's estimate.
        glance: The agent's At a Glance figures.

    Returns:
        At a Glance with CBO's amount beside the agent's for each period,
        then a table with one row per component: CBO's amount beside the
        agent's over the same fiscal years. The agent's amounts are the
        estimate's own, not Claude's copy of them.
    """
    agent_first = estimate.outline.first_year
    headers = ["By Fiscal Year, Millions of Dollars"]
    for length in LENGTHS:
        cbo_period = period_label(comparison.first_year, length)
        agent_period = period_label(agent_first, length)
        headers += [f"CBO {cbo_period}", f"Agent {agent_period}"]
    box_rows = [
        glance_row(DIRECT_SPENDING, comparison.direct_spending, glance.direct_spending),
        glance_row(REVENUES, comparison.revenues, glance.revenues),
        glance_row(DEFICIT, comparison.deficit, glance.deficit),
        glance_row(
            APPROPRIATED,
            comparison.spending_subject_to_appropriation,
            glance.spending_subject_to_appropriation,
        ),
    ]
    box = tabulate(box_rows, headers, tablefmt="pipe", disable_numparse=True)
    rows: list[list[str]] = []
    for line in comparison.lines:
        agent_amount = line_total(line, estimate)
        cbo_text = "" if line.cbo_total is None else amount_text(line.cbo_total)
        agent_text = "" if agent_amount is None else amount_text(agent_amount)
        row = [
            cell(line.cbo_title),
            line.category.replace("_", " "),
            f"{line.first_year}-{line.last_year}",
            cbo_text,
            cell(line.component),
            agent_text,
            cell(line.note),
        ]
        rows.append(row)
    table = tabulate(rows, HEADERS, tablefmt="pipe", disable_numparse=True)
    return f"""\
At a Glance:

{box}

\\* = between zero and $500,000.

Components:

{table}"""
