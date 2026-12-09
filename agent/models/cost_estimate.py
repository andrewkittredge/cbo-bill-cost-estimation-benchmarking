from pydantic import BaseModel, computed_field

from agent.models.budget_category import BudgetCategory
from agent.models.glance import Glance
from agent.models.line_item import LineItem
from agent.models.outline import Outline
from agent.models.windows import Windows

# How many fiscal years At a Glance's second and third periods cover.
FIVE_YEARS = 5
TEN_YEARS = 10


class CostEstimate(BaseModel):
    """A cost estimate of a bill, in the form the Congressional Budget Office uses.

    Written out (`model_dump`), it has its At a Glance figures too, worked
    out from the line items.
    """

    # The bill, what it does, the assumptions and the components.
    outline: Outline
    # The figures: at most one per component, named after it. A component
    # with none was not estimated.
    line_items: list[LineItem]

    def component_total(self, name: str, first_year: int, last_year: int) -> float | None:
        """Add up one component's amounts over a period of fiscal years.

        Args:
            name: The component's name.
            first_year: The period's first fiscal year.
            last_year: Its last.

        Returns:
            The component's outlays (or revenues) over the period, in
            millions of dollars. None if no line item has that name.
        """
        for item in self.line_items:
            if item.name == name:
                return item.total(first_year, last_year)
        return None

    def category_total(self, category: BudgetCategory, years: int) -> float:
        """Add up one part of the budget over the estimate's first years.

        Args:
            category: The part of the budget.
            years: How many fiscal years, from the estimate's first.

        Returns:
            The outlays (or revenues) of that part's components over those
            years, in millions of dollars. A component with no line item
            adds nothing.
        """
        first_year = self.outline.first_year
        last_year = first_year + years - 1
        names = {
            component.name for component in self.outline.components if component.category == category
        }
        totals = [
            item.total(first_year, last_year) for item in self.line_items if item.name in names
        ]
        return sum(totals)

    @computed_field
    @property
    def at_a_glance(self) -> Glance:
        """The figures of the At a Glance box, added up from the line items.

        Each part of the budget over the first year, the first five and the
        first ten. The deficit's are direct spending less revenues. The
        ten-year amount of spending subject to appropriation is None: a
        cost estimate gives it as "not estimated".
        """
        spending = [self.category_total("direct_spending", years) for years in (1, FIVE_YEARS, TEN_YEARS)]
        revenues = [self.category_total("revenues", years) for years in (1, FIVE_YEARS, TEN_YEARS)]
        deficit = [spent - collected for spent, collected in zip(spending, revenues, strict=True)]
        appropriated = "spending_subject_to_appropriation"
        return Glance(
            direct_spending=Windows(first=spending[0], five=spending[1], ten=spending[2]),
            revenues=Windows(first=revenues[0], five=revenues[1], ten=revenues[2]),
            deficit=Windows(first=deficit[0], five=deficit[1], ten=deficit[2]),
            spending_subject_to_appropriation=Windows(
                first=self.category_total(appropriated, 1),
                five=self.category_total(appropriated, FIVE_YEARS),
                ten=None,
            ),
        )
