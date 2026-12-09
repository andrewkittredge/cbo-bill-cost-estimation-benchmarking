from agent.estimate.category_items import category_items
from agent.estimate.glance import Glance
from agent.estimate.windows import Windows
from agent.estimate.windows_of import windows_of
from agent.estimate.year_totals import year_totals
from agent.models.cost_estimate import CostEstimate


def at_a_glance(estimate: CostEstimate) -> Glance:
    """Work out the figures of an estimate's At a Glance box from its line items.

    Args:
        estimate: The estimate.

    Returns:
        Each part of the budget's amounts over the first year, the first
        five and the first ten. The deficit's are direct spending less
        revenues. The ten-year amount of spending subject to appropriation
        is None: a cost estimate gives it as "not estimated".
    """
    first_year = estimate.outline.first_year
    spending_items = category_items(estimate, "direct_spending")
    spending_by_year = year_totals(spending_items, "amount")
    spending = windows_of(spending_by_year, first_year)
    revenue_items = category_items(estimate, "revenues")
    revenue_by_year = year_totals(revenue_items, "amount")
    revenues = windows_of(revenue_by_year, first_year)
    years = spending_by_year.keys() | revenue_by_year.keys()
    deficit_by_year = {
        year: spending_by_year.get(year, 0.0) - revenue_by_year.get(year, 0.0) for year in years
    }
    deficit = windows_of(deficit_by_year, first_year)
    appropriated_items = category_items(estimate, "spending_subject_to_appropriation")
    appropriated_by_year = year_totals(appropriated_items, "amount")
    appropriated = windows_of(appropriated_by_year, first_year)
    discretionary = Windows(appropriated.first, appropriated.five, None)
    return Glance(spending, revenues, deficit, discretionary)
