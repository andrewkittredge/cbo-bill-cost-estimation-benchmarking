from pathlib import Path

from agent.models.cost_estimate import CostEstimate
from evals.cbo.markdown.template import template

# The page's layout, a Jinja template beside this file.
PATH = Path(__file__).with_name("estimate.md.jinja")
TEMPLATE = template(PATH)

# How many fiscal years Table 1 covers.
YEARS = 10

# Table 1's heading for each part of the budget, in the order it gives them.
CATEGORIES = [
    ("direct_spending", "Increases or Decreases (-) in Direct Spending"),
    ("revenues", "Increases or Decreases (-) in Revenues"),
    ("spending_subject_to_appropriation", "Increases in Spending Subject to Appropriation"),
]


def estimate_markdown(estimate: CostEstimate) -> str:
    """Write an estimate as markdown, laid out as CBO lays out a cost estimate.

    Args:
        estimate: The estimate.

    Returns:
        At a Glance, the bill's summary, the basis of the estimate, Table 1
        (each component's budget authority and outlays, or revenues, by
        fiscal year, with a total for a part of the budget that has several), then each
        component's basis and inputs. A component with no line item is
        marked not estimated.
    """
    first = estimate.outline.first_year
    years = range(first, first + YEARS)
    items = {item.name: item for item in estimate.line_items}
    return TEMPLATE.render(
        outline=estimate.outline,
        glance=estimate.at_a_glance,
        items=items,
        first=first,
        years=years,
        categories=CATEGORIES,
    )
