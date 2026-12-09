from pydantic import BaseModel

from agent.models.windows import Windows


class Glance(BaseModel):
    """The figures of a cost estimate's At a Glance box, by fiscal year, in millions of dollars."""

    # Direct Spending (Outlays).
    direct_spending: Windows
    # Revenues.
    revenues: Windows
    # Increase or Decrease (-) in the Deficit: direct spending less revenues.
    deficit: Windows
    # Spending Subject to Appropriation (Outlays). Its ten-year amount is
    # not estimated.
    spending_subject_to_appropriation: Windows
