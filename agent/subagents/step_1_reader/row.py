from enum import StrEnum


class Row(StrEnum):
    """A row of At a Glance that a provision of a bill changes."""

    DIRECT_SPENDING = "direct_spending"
    REVENUES = "revenues"
    SPENDING_SUBJECT_TO_APPROPRIATION = "spending_subject_to_appropriation"
