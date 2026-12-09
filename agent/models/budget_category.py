from typing import Literal

# The part of the budget a component changes, as a cost estimate divides it.
# The effect on the deficit is the change in direct spending less the change
# in revenues; spending subject to appropriation is reported apart.
BudgetCategory = Literal["direct_spending", "revenues", "spending_subject_to_appropriation"]
